import math
import time
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from std_srvs.srv import Empty


def normalize_angle(angle: float) -> float:
    while angle > math.pi:
        angle -= 2.0 * math.pi
    while angle < -math.pi:
        angle += 2.0 * math.pi
    return angle


class YildizCizNode(Node):
    def __init__(self):
        super().__init__('yildiz_ciz')

        self.declare_parameter('kenar', 4.0)
        self.kenar = float(self.get_parameter('kenar').value)

        self.pose: Pose | None = None
        self.cmd_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.pose_sub = self.create_subscription(Pose, '/turtle1/pose', self._pose_cb, 10)
        self.clear_cli = self.create_client(Empty, '/clear')

    def _pose_cb(self, msg: Pose):
        self.pose = msg

    def _step_spin(self, sleep_sec: float = 0.03):
        rclpy.spin_once(self, timeout_sec=0.02)
        if sleep_sec > 0:
            time.sleep(sleep_sec)
        rclpy.spin_once(self, timeout_sec=0.02)

    def stop(self):
        msg = Twist()
        for _ in range(5):
            self.cmd_pub.publish(msg)
            self._step_spin(0.02)

    def wait_for_pose(self, timeout_sec: float = 10.0) -> bool:
        self.get_logger().info('/turtle1/pose bekleniyor...')
        deadline = time.monotonic() + timeout_sec
        while rclpy.ok() and self.pose is None and time.monotonic() < deadline:
            rclpy.spin_once(self, timeout_sec=0.1)
        if self.pose is None:
            self.get_logger().error('/turtle1/pose verisi gelmedi.')
            return False
        self.get_logger().info(
            f'Ilk pose: x={self.pose.x:.2f}, y={self.pose.y:.2f}, theta={self.pose.theta:.2f}'
        )
        return True

    def call_clear(self):
        if not self.clear_cli.wait_for_service(timeout_sec=5.0):
            self.get_logger().warning('/clear servisi bulunamadi.')
            return
        future = self.clear_cli.call_async(Empty.Request())
        deadline = time.monotonic() + 5.0
        while rclpy.ok() and not future.done() and time.monotonic() < deadline:
            rclpy.spin_once(self, timeout_sec=0.05)
        self.get_logger().info('/clear servisi cagrildi.')

    def rotate_to_yaw(self, target_yaw: float, tol: float = 0.03):
        target_yaw = normalize_angle(target_yaw)
        while rclpy.ok():
            self._step_spin(0.03)
            if self.pose is None:
                continue
            err = normalize_angle(target_yaw - self.pose.theta)
            if abs(err) <= tol:
                break
            cmd = Twist()
            cmd.angular.z = max(-1.8, min(1.8, 2.5 * err))
            if abs(cmd.angular.z) < 0.45:
                cmd.angular.z = 0.45 if err > 0 else -0.45
            self.cmd_pub.publish(cmd)
        self.stop()

    def rotate_ccw(self, angle_deg: float):
        self._step_spin(0.05)
        if self.pose is None:
            return
        goal_yaw = normalize_angle(self.pose.theta + math.radians(angle_deg))
        self.rotate_to_yaw(goal_yaw)

    def move_distance(self, dist_target: float, speed: float = 1.6):
        self._step_spin(0.05)
        if self.pose is None:
            return
        x0, y0 = self.pose.x, self.pose.y
        while rclpy.ok():
            self._step_spin(0.03)
            if self.pose is None:
                continue
            traveled = math.hypot(self.pose.x - x0, self.pose.y - y0)
            rem = dist_target - traveled
            if rem <= 0.02:
                break
            cmd = Twist()
            cmd.linear.x = min(speed, max(0.45, 1.5 * rem))
            self.cmd_pub.publish(cmd)
        self.stop()

    def go_to_goal(self, gx: float, gy: float, tol: float = 0.06):
        last_print = 0.0
        while rclpy.ok():
            self._step_spin(0.03)
            if self.pose is None:
                continue
            dx = gx - self.pose.x
            dy = gy - self.pose.y
            dist = math.hypot(dx, dy)

            now = time.monotonic()
            if now - last_print >= 1.0:
                self.get_logger().info(
                    f'Konum: ({self.pose.x:.2f}, {self.pose.y:.2f}, th={self.pose.theta:.2f}) | Hedef: ({gx}, {gy}) | Kalan: {dist:.2f}'
                )
                last_print = now

            if dist <= tol:
                break

            desired_yaw = math.atan2(dy, dx)
            yaw_err = normalize_angle(desired_yaw - self.pose.theta)

            cmd = Twist()
            if abs(yaw_err) > 0.15:
                cmd.angular.z = max(-1.8, min(1.8, 2.5 * yaw_err))
                if abs(cmd.angular.z) < 0.45:
                    cmd.angular.z = 0.45 if yaw_err > 0 else -0.45
            else:
                cmd.angular.z = max(-1.5, min(1.5, 2.0 * yaw_err))
                cmd.linear.x = min(1.8, max(0.45, 1.5 * dist))

            self.cmd_pub.publish(cmd)
        self.stop()

    def run(self):
        if not self.wait_for_pose():
            return

        self.call_clear()

        self.get_logger().info('Baslangic noktasi (3.0, 3.0) konumuna gidiliyor...')
        self.go_to_goal(3.0, 3.0)
        self.rotate_to_yaw(0.0)
        self.get_logger().info('Baslangic noktasi ve 0 derece yon tamam.')

        self.get_logger().info(f'5 koseli yildiz basliyor (kenar={self.kenar}, 144 derece sola donus)...')
        for i in range(5):
            self.get_logger().info(f'Kenar {i + 1}/5 ({self.kenar} birim) gidiliyor...')
            self.move_distance(self.kenar)
            self.get_logger().info(f'Kose {i + 1}/5: 144 derece sola donuluyor...')
            self.rotate_ccw(144.0)

        self.stop()
        self.get_logger().info('Yildiz cizimi tamamlandi!')


def main(args=None):
    rclpy.init(args=args)
    node = YildizCizNode()
    try:
        node.run()
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
