---
post_title: "AWS Stencil Reference"
author1: "copilot-architecture"
post_slug: "aws-stencils"
microsoft_alias: "copilot"
featured_image: ""
categories: ["reference"]
tags: ["aws", "draw.io", "stencils"]
ai_note: "AI-generated stencil reference"
summary: "AWS Architecture 2024 draw.io stencil styles"
post_date: "2026-03-28"
---

## :building_construction: Grouping Containers

| Container | Style |
|-----------|-------|
| AWS Cloud | `shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_aws_cloud;strokeColor=#232F3E` |
| Region | `shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_region;strokeColor=#00A4A6` |
| VPC | `shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_vpc2;strokeColor=#8C4FFF` |
| AZ | `shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_availability_zone;strokeColor=#00A4A6` |
| Public Subnet | `shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_security_group;strokeColor=#7AA116;fillColor=#E9F3E6` |
| Private Subnet | `shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_security_group;strokeColor=#00A4A6;fillColor=#E6F6F7` |

## :gear: Compute (fillColor=#ED7100)

| Service | resIcon |
|---------|---------|
| EC2 | `mxgraph.aws4.ec2` |
| Lambda | `mxgraph.aws4.lambda` |
| ECS | `mxgraph.aws4.ecs` |
| EKS | `mxgraph.aws4.eks` |

## :electric_plug: Networking (fillColor=#8C4FFF)

| Service | resIcon |
|---------|---------|
| ALB/NLB | `mxgraph.aws4.elastic_load_balancing` |
| CloudFront | `mxgraph.aws4.cloudfront` |
| Route 53 | `mxgraph.aws4.route_53` |
| NAT Gateway | `mxgraph.aws4.nat_gateway` |
| Transit Gateway | `mxgraph.aws4.transit_gateway` |
| API Gateway | `mxgraph.aws4.api_gateway` (fillColor=#E7157B) |

## :card_file_box: Database (fillColor=#C925D1)

| Service | resIcon |
|---------|---------|
| RDS | `mxgraph.aws4.rds` |
| Aurora | `mxgraph.aws4.aurora` |
| DynamoDB | `mxgraph.aws4.dynamodb` |
| ElastiCache | `mxgraph.aws4.elasticache` |

## :package: Storage (fillColor=#3F8624)

| Service | resIcon |
|---------|---------|
| S3 | `mxgraph.aws4.s3` |
| EFS | `mxgraph.aws4.efs` |

## :puzzle_piece: Integration (fillColor=#E7157B)

| Service | resIcon |
|---------|---------|
| SQS | `mxgraph.aws4.sqs` |
| SNS | `mxgraph.aws4.sns` |
| EventBridge | `mxgraph.aws4.eventbridge` |

## :lock: Security (fillColor=#DD344C)

| Service | resIcon |
|---------|---------|
| IAM | `mxgraph.aws4.identity_and_access_management` |
| WAF | `mxgraph.aws4.waf` |
| KMS | `mxgraph.aws4.key_management_service` |
| Secrets Manager | `mxgraph.aws4.secrets_manager` |
| GuardDuty | `mxgraph.aws4.guardduty` |

## :warning: Finding Overlays

| Severity | Style |
|----------|-------|
| Critical | `strokeColor=#FF0000;fontColor=#FF0000;dashed=1;dashPattern=5 5` |
| High | `strokeColor=#FF8C00;fontColor=#FF8C00;dashed=1;dashPattern=5 5` |
| Medium | `strokeColor=#FFD700;fontColor=#FFD700;dashed=1;dashPattern=3 3` |
