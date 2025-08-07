
# Serverless Subnet Calculator (AWS)

**Backend:** AWS Lambda (Python) + API Gateway (HTTP API) via AWS SAM  
**Frontend:** Static HTML/JS (S3 + CloudFront)  
**CI/CD:** GitHub Actions with AWS OIDC

## Local dev
```bash
# Backend
cd backend
sam build
sam local start-api
# -> http://127.0.0.1:3000/api/subnet

# Frontend
cd ../frontend
# serve index.html using any static server
python3 -m http.server 5173
# open http://127.0.0.1:5173 and set API_BASE in index.html to http://127.0.0.1:3000
```

## First deploy (manual)
```bash
cd backend
sam build
sam deploy --guided
# copy the API endpoint from the Outputs

# then edit frontend/index.html and set API_BASE to the API endpoint
# upload frontend to S3, put CloudFront in front (or use Amplify Hosting)
```

## GitHub Actions (recommended)
Create an IAM Role for GitHub OIDC with these permissions:
- CloudFormation, Lambda, API Gateway, S3, CloudFront (deploy scope)
- Trust policy: GitHub OIDC provider with your repo

Set these GitHub **Secrets**:
- `AWS_ROLE_TO_ASSUME` – arn:aws:iam::<account>:role/<YourRoleForGitHubOIDC>
- `S3_BUCKET` – your public website bucket for the frontend (e.g., ipcalc-frontend-123)
- `CF_DISTRIBUTION_ID` – your CloudFront distribution ID (optional but recommended)

Push to `main`:
- Changes in `backend/` trigger SAM deploy
- Changes in `frontend/` sync files to S3 and invalidate CloudFront
```

## API contract
POST `/api/subnet`
```json
{
  "cidr": "192.168.10.0/24",
  "split_by": "prefix | count | hosts",
  "value": 26
}
```
Response:
```json
{
  "info": { "...": "..." },
  "subnets": [ {"cidr":"192.168.10.0/26","size":64} ]
}
```

## Next steps
- Add IPv6 UI toggles and formatting.
- Add CSV/JSON export endpoints.
- Add a VLSM planner (`split_by: "vlsm"` with a list of host sizes).
