"""Draws the architecture diagram as an SVG file, without any dependency.

    python3 scripts/make_architecture.py

The layout follows the conventions of AWS architecture diagrams: an AWS Cloud group, a Region
group, a VPC group, one icon per service or resource, and numbered steps. The icons are the AWS
Architecture Icons, copied unchanged to `docs/aws-icons` (see the README there) and placed inline
in the output.
"""

import itertools
import re
from pathlib import Path

ROOT = Path(__file__).parents[1]
OUT = ROOT / "docs" / "architecture.svg"
ICON_DIR = ROOT / "docs" / "aws-icons"

FONT = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
SURFACE = "#fcfcfb"
INK = "#16191f"
MUTED = "#545b64"
LINE = "#545b64"

CLOUD = "#232f3e"
REGION = "#00a4a6"
VPC = "#8c4fff"
SUBNET = "#147eba"

HALF = 28  # half the side of an icon as drawn

ICONS = {
    "waf": "Arch_AWS-WAF_48.svg",
    "alb": "Arch_Elastic-Load-Balancing_48.svg",
    "fargate": "Arch_AWS-Fargate_48.svg",
    "rds": "Arch_Amazon-RDS_48.svg",
    "ecr": "Arch_Amazon-Elastic-Container-Registry_48.svg",
    "parameters": "Res_AWS-Systems-Manager_Parameter-Store_48_Light.svg",
    "ssm": "Arch_AWS-Systems-Manager_48.svg",
    "instance": "Res_Amazon-EC2_Instance_48_Light.svg",
    "bucket": "Res_Amazon-Simple-Storage-Service_Bucket_48.svg",
    "cloudfront": "Arch_Amazon-CloudFront_48.svg",
    "user": "Res_User_48_Light.svg",
    "internet": "Res_Internet-alt1_48_Light.svg",
    "cloud": "AWS-Cloud_32.svg",
    "region": "Region_32.svg",
    "vpc": "Arch_Amazon-Virtual-Private-Cloud_32.svg",
}

_serial = itertools.count()


def icon(name: str, x: float, y: float, size: float) -> str:
    """One icon file as a nested SVG element, with its own coordinate system."""
    source = (ICON_DIR / ICONS[name]).read_text()
    view_box = re.search(r'viewBox="([^"]+)"', source).group(1)
    inner = source[source.index(">", source.index("<svg")) + 1 : source.rindex("</svg>")]
    inner = re.sub(r"<title>.*?</title>", "", inner, flags=re.S)
    inner = re.sub(r"<!--.*?-->", "", inner, flags=re.S)
    # The files repeat ids such as "linearGradient-1". Each placed icon gets its own prefix, so
    # that a gradient of one icon is not taken for the gradient of another.
    prefix = f"i{next(_serial)}-"
    inner = re.sub(r'\bid="([^"]+)"', rf'id="{prefix}\1"', inner)
    inner = re.sub(r"url\(#([^)]+)\)", rf"url(#{prefix}\1)", inner)
    inner = re.sub(r'href="#([^"]+)"', rf'href="#{prefix}\1"', inner)
    inner = re.sub(r">\s+<", "><", inner).strip()
    return (
        f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="{view_box}" '
        f'xmlns:xlink="http://www.w3.org/1999/xlink">{inner}</svg>'
    )


def text(x: float, y: float, content: str, size: int = 12, colour: str = INK, anchor: str = "middle", weight: str = "400") -> str:
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT}" font-size="{size}" '
        f'font-weight="{weight}" fill="{colour}">{content}</text>'
    )


def tile(cx: float, cy: float, name: str, title: str, notes: tuple[str, ...] = (), above: bool = False) -> str:
    """One service or resource: its icon, its name, and notes in a lighter colour."""
    parts = [icon(name, cx - HALF, cy - HALF, 2 * HALF)]
    lines = [(title, INK, "600"), *((note, MUTED, "400") for note in notes)]
    y = cy - HALF - 9 - 15 * (len(lines) - 1) if above else cy + HALF + 17
    for content, colour_, weight in lines:
        parts.append(text(cx, y, content, 12, colour_, weight=weight))
        y += 15
    return "".join(parts)


def arrow(points: list[tuple[float, float]], dashed: bool = False, head: bool = True) -> str:
    path = " ".join(f"{x},{y}" for x, y in points)
    dash = ' stroke-dasharray="5 4"' if dashed else ""
    marker = ' marker-end="url(#head)"' if head else ""
    return f'<polyline points="{path}" fill="none" stroke="{LINE}" stroke-width="1.6"{dash}{marker}/>'


def step(x: float, y: float, number: int) -> str:
    return f'<circle cx="{x}" cy="{y}" r="10" fill="{CLOUD}"/>' + text(x, y + 4, str(number), 11, "#fff", weight="700")


def note(x: float, y: float, content: str, anchor: str = "middle") -> str:
    return text(x, y, content, 11, MUTED, anchor=anchor)


def group(x: float, y: float, w: float, h: float, colour: str, label: str, corner: str = "", dashed: bool = False) -> str:
    """A group box. AWS diagrams put the group's icon in the top left corner, the label next to it."""
    dash = ' stroke-dasharray="6 4"' if dashed else ""
    parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{colour}" stroke-width="1.6"{dash}/>']
    indent = 10
    if corner:
        parts.append(icon(corner, x, y, 28))
        indent = 38
    parts.append(text(x + indent, y + 19, label, 12, colour, anchor="start", weight="600"))
    return "".join(parts)


def diagram() -> str:
    width, height = 1170, 660
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        'role="img" aria-label="Architecture: requests pass AWS WAF and an Application Load Balancer to one AWS Fargate '
        'task, which reads an Amazon RDS PostgreSQL database; images are stored in Amazon S3 and served by Amazon CloudFront">',
        f'<defs><marker id="head" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0,0 L10,5 L0,10 Z" fill="{LINE}"/></marker></defs>',
        f'<rect width="{width}" height="{height}" fill="{SURFACE}"/>',
        group(148, 50, 887, 592, CLOUD, "AWS Cloud", corner="cloud"),
        group(166, 95, 734, 530, REGION, "Region: eu-central-1", corner="region", dashed=True),
        group(310, 195, 310, 412, VPC, "VPC, no NAT gateway", corner="vpc"),
        group(450, 415, 150, 178, SUBNET, ""),
        text(460, 583, "Isolated subnets", 12, SUBNET, anchor="start", weight="600"),
    ]

    # The request path.
    parts += [
        tile(70, 300, "user", "Buyers and", ("sellers",)),
        tile(235, 300, "waf", "AWS WAF"),
        tile(370, 300, "alb", "Application", ("Load Balancer", "443, 80 to 443")),
        tile(525, 300, "fargate", "AWS Fargate", ("one ECS task, ARM64", "0.25 vCPU, 0.5 GB"), above=True),
        tile(525, 480, "rds", "Amazon RDS", ("PostgreSQL 16", "db.t4g.micro")),
        arrow([(102, 300), (203, 300)]),
        arrow([(267, 300), (338, 300)]),
        arrow([(402, 300), (493, 300)]),
        arrow([(525, 332), (525, 448)]),
        step(152, 300, 1),
        step(447, 300, 2),
        step(525, 385, 3),
    ]

    # What the task starts from and reads.
    parts += [
        tile(715, 165, "ecr", "Amazon ECR", ("image",)),
        tile(835, 165, "parameters", "Parameter Store", ("secrets",)),
        arrow([(835, 133), (835, 116), (655, 116), (655, 287), (557, 287)], dashed=True),
        arrow([(683, 165), (655, 165)], dashed=True, head=False),
    ]

    # Images.
    parts += [
        tile(790, 330, "bucket", "Amazon S3", ("private bucket,", "direct upload")),
        tile(968, 330, "cloudfront", "Amazon", ("CloudFront", "origin access", "control")),
        arrow([(557, 307), (700, 307), (700, 330), (758, 330)]),
        note(648, 347, "signs upload", anchor="start"),
        note(648, 360, "addresses", anchor="start"),
        arrow([(936, 330), (822, 330)]),
        arrow([(70, 268), (70, 28), (968, 28), (968, 298)]),
        note(520, 20, "images"),
        step(700, 300, 4),
        step(470, 28, 5),
    ]

    # Text messages.
    parts += [
        tile(1100, 500, "internet", "SMS provider", ("login codes,", "notifications")),
        arrow([(557, 318), (640, 318), (640, 500), (1068, 500)]),
        step(960, 500, 6),
    ]

    # Operator access to the database.
    parts += [
        tile(70, 480, "user", "Operator"),
        tile(235, 480, "ssm", "AWS Systems", ("Manager", "port forwarding")),
        tile(380, 480, "instance", "Bastion", ("t4g.nano",)),
        arrow([(102, 480), (203, 480)]),
        arrow([(267, 480), (348, 480)]),
        arrow([(412, 480), (493, 480)]),
        step(152, 480, 7),
    ]

    parts.append("</svg>")
    return "".join(parts)


if __name__ == "__main__":
    OUT.write_text(diagram() + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}")
