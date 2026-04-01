from diagrams import Diagram
from diagrams.aws.network import APIGateway
from diagrams.aws.compute import Lambda
from diagrams.aws.database import Dynamodb

with Diagram("AWS Simple API Architecture", show=False, direction="LR"):
    api = APIGateway("API Gateway")
    logic = Lambda("Python Processor")
    db = Dynamodb("Data Store")

    api >> logic >> db
