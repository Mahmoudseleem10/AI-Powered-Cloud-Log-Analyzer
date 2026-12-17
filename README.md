# AI-Powered Cloud Log Analyzer

Serverless system on AWS that analyzes application error logs using AI and generates a report with the problem, likely cause, and suggested fix for each error.

## Architecture

S3 (logs/) → Lambda → Gemini API → S3 (reports/)

- **Terraform**: provisions all infrastructure
- **S3**: stores log files and generated reports
- **Lambda (Python 3.12)**: reads the log, calls Gemini, writes the report
- **IAM**: least-privilege execution role
- **Gemini API**: analyzes errors (with retry on 429/503)

## Usage

```bash
terraform init
terraform apply -var="gemini_key=YOUR_KEY"

aws s3 cp app.log s3://$(terraform output -raw bucket)/logs/app.log
aws s3 cp s3://$(terraform output -raw bucket)/reports/app.log.md -
```

## Cleanup

```bash
terraform destroy -var="gemini_key=YOUR_KEY"
```

## Notes

Never commit `terraform.tfstate` or your API key.


![Architecture](docs/architecture.svg)