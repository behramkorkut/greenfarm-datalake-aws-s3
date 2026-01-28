# GreenFarm Data Lake - AWS S3 Project

## Description

Production-grade ETL pipeline for IoT sensor data processing on AWS S3.
This project demonstrates a complete Data Lake implementation following industry best practices: data ingestion, transformation, archiving, and governance.

## Project Overview

GreenFarm deploys IoT sensors across agricultural fields to monitor:
- **Temperature** (°C)
- **Humidity** (%)
- **Timestamp** (5-minute intervals)

This pipeline processes raw JSON data from 5 sensors, transforms it into optimized Parquet format, and manages the complete data lifecycle.





## Features

### Data Transformations
- ✅ Timestamp conversion to datetime objects
- ✅ Column renaming (French localization for analysts)
- ✅ Date and hour extraction
- ✅ **Rolling average temperature** (3-measurement window)
- ✅ **Humidity status categorization** (Low/Normal/High)
- ✅ Missing value handling

### Data Engineering Best Practices
- ✅ **Modular architecture** (separation of concerns)
- ✅ **Configuration externalization** (YAML)
- ✅ **Comprehensive logging** (timestamped logs)
- ✅ **Parquet format** (~70% compression vs JSON)
- ✅ **Automated archiving** with timestamps
- ✅ **AWS IAM security** (principle of least privilege)

## Data Statistics

| Metric | Value |
|--------|-------|
| Total records | 600 |
| Number of sensors | 5 |
| Time period | 1 day (08:00 - 17:55) |
| Sampling frequency | 5 minutes |
| Temperature range | 13.52°C - 26.16°C |
| Average temperature | 20.1°C |
| Humidity range | 35% - 69% |
| Average humidity | 49.6% |

## Technologies

- **Cloud**: AWS S3 (eu-west-3 / Paris)
- **Language**: Python 3.9+
- **Libraries**: 
  - `boto3` - AWS SDK for Python
  - `pandas` - Data manipulation
  - `pyarrow` - Parquet I/O
  - `pyyaml` - Configuration management

## Project Structure
```
greenfarm-datalake/ 
├── config/ 
│   └── config.yaml # Centralized configuration 
├── data/ 
│   ├── raw/ # Local raw data (temp) 
│   └── processed/ # Local processed data (temp) 
├── logs/ # Execution logs 
├── src/ 
│   ├── config_loader.py # Configuration loader 
│   ├── s3_manager.py # AWS S3 operations 
│   ├── data_transformer.py # Data transformations 
│   ├── main.py # Main orchestrator 
│   └── verify_parquet.py # Parquet verification tool 
├── venv/ # Python virtual environment 
├── .gitignore 
├── README.md 
├── ARCHITECTURE.md 
├── USAGE.md 
├── CHANGELOG.md 
└── requirements.txt
```


## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- AWS CLI configured
- AWS account with S3 access
- IAM user with required permissions

### Installation

1. **Clone the repository**

```bash
git clone <repository-url>
cd greenfarm-datalake
```

    Create virtual environment
```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate     # On Windows
```

    Install dependencies
```bash
pip install -r requirements.txt
```
    Configure AWS credentials
```bash
aws configure
```
Enter:

    AWS Access Key ID
    AWS Secret Access Key
    Default region: eu-west-3
    Default output format: json

    Update configuration

Edit config/config.yaml:

    Change bucket_name (must be globally unique)
    Adjust region if needed

Usage

Run the complete pipeline:
```bash
python src/main.py
```
Verify the generated Parquet file:
```bash
python src/verify_parquet.py
```
Check logs:
```bash
ls -lh logs/
cat logs/pipeline_<timestamp>.log
```
🔒 Security

    ✅ IAM authentication via AWS CLI
    ✅ No hardcoded credentials in source code
    ✅ Externalized configuration (YAML)
    ✅ Private bucket by default
    ✅ GDPR compliance (EU region: eu-west-3)
    ✅ Principle of least privilege applied

Required IAM Permissions
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:CreateBucket",
        "s3:ListBucket",
        "s3:GetObject",
        "s3:PutObject",
        "s3:DeleteObject",
        "s3:CopyObject"
      ],
      "Resource": [
        "arn:aws:s3:::greenfarm-datalake-*",
        "arn:aws:s3:::greenfarm-datalake-*/*"
      ]
    }
  ]
}
```

### Performance

    Execution time: ~2 seconds for 600 records
    Compression: 70% size reduction (JSON → Parquet)
    Read performance: 10x faster queries vs JSON
    Scalability: Architecture ready for millions of records
    AWS Cost: ~$0.023/GB/month (STANDARD storage class)

### Data Flow

┌─────────────┐
│   Sensors   │ (5 IoT devices)
└──────┬──────┘
       │ Daily JSON export
       ▼
┌──────────────────┐
│  raw/current/    │ ← Upload raw file
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│  Transformation  │ ← Pandas processing
│  • Clean         │
│  • Enrich        │
│  • Convert       │
└──────┬───────────┘
       │
       ├─────────────────┐
       ▼                 ▼
┌──────────────┐  ┌─────────────────┐
│  processed/  │  │  raw/archived/  │
│  (Parquet)   │  │  (JSON + ts)    │
└──────────────┘  └─────────────────┘

🧪 Testing

Sample data: data/raw/iot.json (600 records, 5 sensors)

Expected results:

    ✅ Bucket created on AWS S3
    ✅ File uploaded to raw/current/
    ✅ Transformations applied (8 columns)
    ✅ Parquet saved to processed/
    ✅ Raw file archived with timestamp
    ✅ raw/current/ empty after processing

## Troubleshooting
Error: "Bucket name already exists"

Bucket names must be globally unique across all AWS accounts. Change the name in config/config.yaml.
Error: "Credentials not found"

Run aws configure and enter your AWS credentials.
Error: "Access Denied"

Check that your IAM user has the required S3 permissions listed above.
Folder raw/current/ not visible in S3 console

This is normal! S3 only displays prefixes containing objects. An empty "folder" doesn't exist in S3.
🗑️ Cleanup (Avoid AWS charges)

## Empty the bucket
```bash
python src/cleanup_aws.py


# Or via AWS Console:
# 1. Go to S3 console
# 2. Select bucket → Empty
# 3. Select bucket → Delete
```

## Documentation

    AWS S3 Documentation
    Boto3 Documentation
    Pandas Documentation
    PyArrow Documentation

## Future Enhancements
Version 1.1

    Unit tests (pytest)
    CI/CD with GitHub Actions
    Docker containerization

Version 1.2

    AWS Lambda integration
    EventBridge scheduling
    SNS notifications on failure

Version 2.0

    Multi-format support (CSV, Avro, ORC)
    Date-based partitioning
    AWS Glue Data Catalog
    AWS Athena SQL queries
    Data quality checks (Great Expectations)

## Related Projects

    MinIO version: greenfarm-datalake-minio
    Demonstrates portability: same code, different storage backend

## Author

Behram Korkut. - Data Engineer
Part of course: Modern Database Approaches
## License

MIT License - Educational project

## Acknowledgments

    For the comprehensive Data Engineering curriculum
    AWS for providing Free Tier resources
    The open-source community for excellent tools (Pandas, PyArrow, Boto3)

Built with ❤️ by a Data Engineer who cares about code quality, security, and best practices.

"The best code is modular, documented, and cloud-agnostic.