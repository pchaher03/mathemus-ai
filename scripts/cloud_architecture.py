"""Mathemus AI: AWS cloud architecture diagram.

Draws what the Terraform in ../infra builds, using the `diagrams` library
(https://diagrams.mingrammer.com).

Setup (once):
    pip install diagrams
    # plus Graphviz:  brew install graphviz  |  sudo apt-get install graphviz

Run:
    python scripts/architecture.py

Writes mathemus_architecture.png next to this script.
"""

from pathlib import Path

from diagrams import Cluster, Diagram, Edge
from diagrams.aws.compute import ECR, Lambda
from diagrams.aws.cost import Budgets
from diagrams.aws.database import Dynamodb
from diagrams.aws.general import Users
from diagrams.aws.management import CloudwatchLogs
from diagrams.aws.ml import Bedrock
from diagrams.aws.network import CloudFront
from diagrams.aws.security import WAF
from diagrams.aws.storage import SimpleStorageServiceS3Bucket
from diagrams.onprem.client import Client
from diagrams.onprem.container import Docker
from diagrams.onprem.iac import Terraform

OUT_DIR = Path(__file__).resolve().parent
OUT_FILE = str(OUT_DIR / "mathemus_architecture")

# --- Look ------------------------------------------------------------------------
FONT = "Helvetica"

graph_attr = {
    "fontname": FONT,
    "fontsize": "26",
    "labelloc": "t",
    "pad": "0.3",
    "nodesep": "0.45",
    "ranksep": "0.9",
    "splines": "spline",
    "bgcolor": "white",
    "dpi": "160",
}
node_attr = {"fontname": FONT, "fontsize": "12"}
edge_attr = {"fontname": FONT, "fontsize": "11", "color": "#5b6573", "fontcolor": "#3a414b"}


def cluster(label: str, fill: str, border: str, style: str = "rounded,filled") -> dict:
    return {
        "label": label,
        "fontname": FONT,
        "fontsize": "14",
        "fontcolor": "#232f3e",
        "bgcolor": fill,
        "pencolor": border,
        "penwidth": "1.6",
        "style": style,
        "margin": "14",
    }


# Edge styles: one colour per kind of traffic, so the picture reads at a glance.
def web(label: str = "") -> Edge:  # browser traffic
    return Edge(label=label, color="#1f6feb", penwidth="2.2")


def api(label: str = "") -> Edge:  # /chat, /feedback, /health
    return Edge(label=label, color="#d9480f", penwidth="2.2")


def data(label: str = "") -> Edge:  # backend -> AWS services
    return Edge(label=label, color="#2f9e44", penwidth="1.8")


def ops(label: str = "") -> Edge:  # deploy / ops paths
    return Edge(label=label, color="#868e96", style="dashed", penwidth="1.4")


with Diagram(
    "Mathemus AI on AWS",
    filename=OUT_FILE,
    outformat="png",
    direction="LR",
    show=False,
    graph_attr=graph_attr,
    node_attr=node_attr,
    edge_attr=edge_attr,
):
    students = Users("Students\n(browser)")

    with Cluster("Developer laptop", graph_attr=cluster("Developer laptop", "#f8f9fa", "#adb5bd", "rounded,dashed")):
        docker = Docker("docker build\n+ push")
        terraform = Terraform("terraform apply")
        dev = Client("aws s3 sync\nfrontend/dist")
        # Invisible links lay the laptop out as one horizontal row under the AWS box.
        docker >> Edge(style="invis") >> terraform >> Edge(style="invis") >> dev

    with Cluster("AWS  ·  us-east-1", graph_attr=cluster("AWS  ·  us-east-1", "#fbfbfd", "#232f3e")):

        with Cluster("Edge", graph_attr=cluster("Edge  (one public address)", "#eef4ff", "#8fb3f0")):
            waf = WAF("AWS WAF\nrate limits per IP\n/chat 60 · /feedback 30\nper 5 min → 429")
            cdn = CloudFront("CloudFront\nhttps://dxxxx.cloudfront.net")

        with Cluster("Frontend", graph_attr=cluster("Frontend", "#f1f8ee", "#9fcf8f")):
            site = SimpleStorageServiceS3Bucket("S3 bucket (private)\nReact build\nread via OAC only")

        with Cluster("Backend", graph_attr=cluster("Backend", "#fff4e6", "#f5b971")):
            fn = Lambda("Lambda (FastAPI)\nleast-privilege IAM role\n1 GB · 60 s · max 5")
            ecr = ECR("ECR\nmathemus-ai-api\nkeeps last 5 images")

        with Cluster("AI", graph_attr=cluster("AI", "#f3f0ff", "#b197fc")):
            llm = Bedrock("Amazon Bedrock\nQwen3 32B\n≤ 400 output tokens")

        with Cluster("Data & observability", graph_attr=cluster("Data & observability", "#e6fcf5", "#63e6be")):
            db = Dynamodb("DynamoDB\nfeedback table\non-demand")
            logs = CloudwatchLogs("CloudWatch Logs\n14-day retention")

        with Cluster("Cost guard", graph_attr=cluster("Cost guard", "#fff5f5", "#ffa8a8")):
            budget = Budgets("AWS Budgets\n$20 / month\nemail at 80% · 100%")

    # --- Request path ----------------------------------------------------------
    students >> web("HTTPS") >> waf >> web() >> cdn
    cdn >> web("/  (cached)") >> site
    cdn >> api("/chat · /feedback · /health\nno cache + X-Origin-Verify") >> fn

    # --- What the backend touches ---------------------------------------------
    fn >> data("Converse API") >> llm
    fn >> data("PutItem") >> db
    fn >> data("logs") >> logs

    # --- Deploy paths ----------------------------------------------------------
    docker >> ops("push image") >> ecr
    ecr >> ops("pulls image") >> fn
    dev >> ops("upload") >> site
    terraform >> ops("provisions all") >> cdn
