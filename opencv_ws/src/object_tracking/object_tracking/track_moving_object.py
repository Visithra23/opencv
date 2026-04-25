#!/usr/bin/env python3
"""
ROS2 Human Follower – Kalman Filter + Reactive VFF  (fixed)
============================================================
Key fixes vs v1:
  - Track selected by age alone first; speed gate only after age > 10
  - Human locked by track_id across scans (no per-scan re-election flip)
  - VFF repulsion capped so it never cancels attraction
  - angular command derived directly from bearing, not from VFF resultant
  - debug=True prints state every scan so you can see what is happening
"""

import math
import time
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import numpy as np
import rclpy
from rclpy.node import Node
from rcl_interfaces.msg import SetParametersResult
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from std_msgs.msg import String
from visualization_msgs.msg import Marker, MarkerArray
from builtin_interfaces.msg import Duration


# ══════════════════════════════════════════════════════════════════════════════
@dataclass
class Cluster:
    points: List[Tuple[float, float]] = field(default_factory=list)

    @property
    def centroid(self) -> Tuple[float, float]:
        xs = [p[0] for p in self.points]
        ys = [p[1] for p in self.points]
        return float(np.mean(xs)), float(np.mean(ys))

    @property
    def width(self) -> float:
        if len(self.points) < 2:
            return 0.0
        xs = [p[0] for p in self.points]
        ys = [p[1] for p in self.points]
        return math.hypot(max(xs) - min(xs), max(ys) - min(ys))

    @property
    def dist(self) -> float:
        cx, cy = self.centroid
        return math.hypot(cx, cy)


@dataclass
class Track:
    x:      np.ndarray = field(default_factory=lambda: np.zeros(4))
    P:      np.ndarray = field(default_factory=lambda: np.eye(4) * 0.5)
    Q:      np.ndarray = field(default_factory=lambda: np.diag([0.02, 0.02, 0.3, 0.3]))
    R:      np.ndarray = field(default_factory=lambda: np.diag([0.05, 0.05]))
    age:    int = 0
    missed: int = 0
    tid:    int = 0

    def predict(self, dt: float):
        F = np.array([[1,0,dt,0],[0,1,0,dt],[0,0,1,0],[0,0,0,1]])
        self.x = F @ self.x
        self.P = F @ self.P @ F.T + self.Q

    def update(self, z: np.ndarray):
        H = np.array([[1,0,0,0],[0,1,0,0]])
        S = H @ self.P @ H.T + self.R
        K = self.P @ H.T @ np.linalg.inv(S)
        self.x += K @ (z - H @ self.x)
        self.P  = (np.eye(4) - K @ H) @ self.P
        self.missed = 0
        self.age += 1

    @property
    def pos(self) -> Tuple[float, float]:
        return float(self.x[0]), float(self.x[1])

    @property
    def speed(self) -> float:
        return math.hypot(float(self.x[2]), float(self.x[3]))

    @property
    def dist(self) -> float:
        return math.hypot(float(self.x[0]), float(self.x[1]))


# ══════════════════════════════════════════════════════════════════════════════
class HumanFollowerNode(Node):

    _tid_counter = 0

    def __init__(self):
        super().__init__("human_follower_kf")
        self._decl()
        self._load()
        self.add_on_set_parameters_callback(self._on_param)

        self.cmd_pub    = self.create_publisher(Twist,       "/cmd_vel",          10)
        self.status_pub = self.create_publisher(String,      "/follower/status",  10)
        self.marker_pub = self.create_publisher(MarkerArray, "/follower/markers", 10)

        self.create_subscription(LaserScan, "/scan", self._scan_cb, 10)
        self.create_timer(0.1, self._watchdog)

        self._tracks:    List[Track]   = []
        self._human_tid: Optional[int] = None
        self._last_scan_t = time.time()
        self._state = "WAITING"

        self.get_logger().info("HumanFollower KF v2 ready  (debug=True → watch the logs)")

    # ── params ────────────────────────────────────────────────────────────────
    def _decl(self):
        d = self.declare_parameter
        d("target_distance",   0.8)
        d("max_linear_speed",  0.35)
        d("max_angular_speed", 1.0)
        d("linear_kp",         0.5)
        d("angular_kp",        1.2)
        d("min_obstacle_dist", 0.4)
        d("cluster_threshold", 0.25)
        d("min_cluster_pts",   3)
        d("max_cluster_width", 0.9)
        d("max_match_dist",    0.6)
        d("max_missed",        10)
        d("min_age",           4)
        d("human_min_speed",   0.03)
        d("vff_radius",        1.0)
        d("vff_gain",          0.3)
        d("lost_timeout",      2.5)
        d("debug",             True)

    def _load(self):
        g = lambda n: self.get_parameter(n).value
        self.target_dist   = g("target_distance")
        self.max_lin       = g("max_linear_speed")
        self.max_ang       = g("max_angular_speed")
        self.lin_kp        = g("linear_kp")
        self.ang_kp        = g("angular_kp")
        self.min_obs_dist  = g("min_obstacle_dist")
        self.clust_thresh  = g("cluster_threshold")
        self.min_pts       = g("min_cluster_pts")
        self.max_cw        = g("max_cluster_width")
        self.max_match     = g("max_match_dist")
        self.max_missed    = g("max_missed")
        self.min_age       = g("min_age")
        self.human_min_spd = g("human_min_speed")
        self.vff_radius    = g("vff_radius")
        self.vff_gain      = g("vff_gain")
        self.lost_timeout  = g("lost_timeout")
        self.debug         = g("debug")

    def _on_param(self, _):
        self._load()
        return SetParametersResult(successful=True)

    # ── scan callback ─────────────────────────────────────────────────────────
    def _scan_cb(self, msg: LaserScan):
        now = time.time()
        dt  = max(0.02, min(now - self._last_scan_t, 0.5))
        self._last_scan_t = now

        all_pts  = self._to_points(msg)
        clusters = self._cluster(all_pts)

        for t in self._tracks:
            t.predict(dt)
            t.missed += 1

        self._associate(clusters)
        self._tracks = [t for t in self._tracks if t.missed <= self.max_missed]

        human = self._resolve_human()

        if human and human.age >= self.min_age:
            self._state = "FOLLOWING"
            self._follow(human, all_pts)
        else:
            self._state = "SEARCHING"
            if self.debug:
                if self._tracks:
                    best = max(self._tracks, key=lambda t: t.age)
                    self.get_logger().info(
                        f"[SEARCH] tracks={len(self._tracks)} "
                        f"best: tid={best.tid} age={best.age} "
                        f"speed={best.speed:.3f} dist={best.dist:.2f}")
                else:
                    self.get_logger().info(
                        f"[SEARCH] no tracks | clusters={len(clusters)}")

        self._publish_markers()

    # ── clustering ────────────────────────────────────────────────────────────
    def _to_points(self, msg: LaserScan) -> List[Tuple[float, float]]:
        pts, a = [], msg.angle_min
        for r in msg.ranges:
            if msg.range_min < r < msg.range_max:
                pts.append((r * math.cos(a), r * math.sin(a)))
            a += msg.angle_increment
        return pts

    def _cluster(self, pts: List[Tuple[float, float]]) -> List[Cluster]:
        if not pts:
            return []
        spts = sorted(pts, key=lambda p: math.atan2(p[1], p[0]))
        clusters = [Cluster(points=[spts[0]])]
        for p in spts[1:]:
            prev = clusters[-1].points[-1]
            if math.hypot(p[0]-prev[0], p[1]-prev[1]) < self.clust_thresh:
                clusters[-1].points.append(p)
            else:
                clusters.append(Cluster(points=[p]))
        return [c for c in clusters
                if len(c.points) >= self.min_pts and c.width <= self.max_cw]

    # ── tracking ──────────────────────────────────────────────────────────────
    def _associate(self, clusters: List[Cluster]):
        used_t, used_c = set(), set()
        for ci, c in enumerate(clusters):
            cx, cy = c.centroid
            best_d, best_ti = self.max_match, -1
            for ti, t in enumerate(self._tracks):
                if ti in used_t:
                    continue
                d = math.hypot(cx - t.x[0], cy - t.x[1])
                if d < best_d:
                    best_d, best_ti = d, ti
            if best_ti >= 0:
                self._tracks[best_ti].update(np.array([cx, cy]))
                used_t.add(best_ti)
                used_c.add(ci)
        for ci, c in enumerate(clusters):
            if ci not in used_c:
                cx, cy = c.centroid
                t = Track(tid=HumanFollowerNode._tid_counter)
                HumanFollowerNode._tid_counter += 1
                t.x = np.array([cx, cy, 0.0, 0.0])
                self._tracks.append(t)

    def _resolve_human(self) -> Optional[Track]:
        reliable = [t for t in self._tracks if t.age >= self.min_age]
        if not reliable:
            self._human_tid = None
            return None

        # Keep existing lock if still valid
        if self._human_tid is not None:
            locked = next((t for t in reliable if t.tid == self._human_tid), None)
            if locked:
                # Only unlock if clearly static for a long time
                if locked.age > 20 and locked.speed < self.human_min_spd * 0.3:
                    self._human_tid = None
                else:
                    return locked

        # New election: prefer moving, fall back to closest
        moving = [t for t in reliable if t.speed >= self.human_min_spd]
        pool   = moving if moving else reliable
        best   = min(pool, key=lambda t: t.dist)
        self._human_tid = best.tid
        return best

    # ── control ───────────────────────────────────────────────────────────────
    def _follow(self, human: Track, all_pts: List[Tuple[float, float]]):
        hx, hy = human.pos
        dist   = human.dist
        angle  = math.atan2(hy, hx)   # bearing to human in base_link frame

        # Hard safety stop
        if dist < self.min_obs_dist:
            self._pub_cmd(0.0, 0.0)
            self._pub_status("SAFETY_STOP")
            return

        # ── Linear speed: P control on distance error ─────────────────────
        dist_err = dist - self.target_dist
        linear   = self._clamp(self.lin_kp * dist_err, -self.max_lin, self.max_lin)
        if dist_err < 0:
            linear = max(linear, -0.05)   # barely reverse

        # ── VFF: repulsion from obstacles only ────────────────────────────
        rep_x, rep_y = 0.0, 0.0
        for px, py in all_pts:
            d = math.hypot(px, py)
            if d < 1e-3 or d > self.vff_radius:
                continue
            if math.hypot(px - hx, py - hy) < 0.4:   # skip human's cluster
                continue
            strength = self.vff_gain * (1.0/d - 1.0/self.vff_radius)
            rep_x -= strength * (px / d)
            rep_y -= strength * (py / d)

        # Cap repulsion: never let it overpower attraction
        rep_mag = math.hypot(rep_x, rep_y)
        att_mag = max(abs(self.lin_kp * dist_err), 0.15)
        if rep_mag > att_mag * 0.7:
            s = (att_mag * 0.7) / (rep_mag + 1e-9)
            rep_x *= s; rep_y *= s

        # ── Steer angle = bearing to human + repulsion nudge ─────────────
        # Use bearing angle as primary steer; repulsion nudges it sideways
        nudge_angle = math.atan2(rep_y, rep_x + 1e-9)   # direction of repulsion
        # Weight: mostly bearing, small repulsion nudge
        steer = angle + 0.3 * math.atan2(
            math.sin(nudge_angle - angle),
            math.cos(nudge_angle - angle))

        angular = self._clamp(self.ang_kp * steer, -self.max_ang, self.max_ang)

        # Slow down linear when steering hard
        if abs(steer) > math.radians(25):
            linear *= max(0.2, 1.0 - abs(steer) / math.pi)

        self._pub_cmd(linear, angular)

        msg = (f"FOLLOWING tid={human.tid} dist={dist:.2f} "
               f"angle={math.degrees(angle):.1f}° "
               f"speed={human.speed:.3f} v={linear:.2f} w={angular:.2f}")
        self._pub_status(msg)
        if self.debug:
            self.get_logger().info(msg)

    # ── watchdog ──────────────────────────────────────────────────────────────
    def _watchdog(self):
        if self._state == "FOLLOWING":
            return
        if time.time() - self._last_scan_t > self.lost_timeout:
            self._pub_cmd(0.0, 0.0)
            self._pub_status("LOST")

    # ── markers ───────────────────────────────────────────────────────────────
    def _publish_markers(self):
        ma  = MarkerArray()
        now = self.get_clock().now().to_msg()
        ttl = Duration(sec=0, nanosec=300_000_000)

        d = Marker(); d.action = Marker.DELETEALL
        d.header.frame_id = "base_link"; d.header.stamp = now
        ma.markers.append(d)

        for i, t in enumerate(self._tracks):
            tx, ty = t.pos
            m = Marker()
            m.header.frame_id = "base_link"; m.header.stamp = now
            m.ns = "tracks"; m.id = i; m.type = Marker.CYLINDER
            m.action = Marker.ADD
            m.pose.position.x = tx; m.pose.position.y = ty
            m.pose.position.z = 0.5; m.pose.orientation.w = 1.0
            m.scale.x = m.scale.y = 0.3; m.scale.z = 1.0
            m.lifetime = ttl
            if t.tid == self._human_tid:
                m.color.r, m.color.g, m.color.b, m.color.a = 0.0, 1.0, 0.2, 0.9
            else:
                m.color.r, m.color.g, m.color.b, m.color.a = 1.0, 0.5, 0.0, 0.5
            ma.markers.append(m)

        self.marker_pub.publish(ma)

    # ── helpers ───────────────────────────────────────────────────────────────
    def _pub_cmd(self, v, w):
        t = Twist(); t.linear.x = v; t.angular.z = w
        self.cmd_pub.publish(t)

    def _pub_status(self, s):
        m = String(); m.data = s; self.status_pub.publish(m)

    @staticmethod
    def _clamp(v, lo, hi): return max(lo, min(hi, v))


# ══════════════════════════════════════════════════════════════════════════════
def main(args=None):
    rclpy.init(args=args)
    node = HumanFollowerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node._pub_cmd(0.0, 0.0)
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()