import boto3
from datetime import datetime
import configparser
from util.email_notification import EmailSender
from util.logger import logger
from data_validation.data_validation import DataValidator
import pandas as pd
class FileReader:
    def __init__(self,bucket_name):
        self.bucket_name=bucket_name
        self.config = configparser.ConfigParser()
        self.config.read('config.ini')
        self.prefix = "incoming_files/"
        self.aws_access_key = self.config["aws"]["access_key"]
        self.aws_secret = self.config["aws"]["secret_key"]
        self.s3=boto3.client('s3',aws_access_key_id=self.aws_access_key,aws_secret_access_key=self.aws_secret)
    
    def _read_product_file(self):
        try:
            aws_response = self.s3.list_objects_v2(Bucket=self.bucket_name,Prefix="product_data/")
            file_name = [obj["Key"] for obj in aws_response.get('Contents',[]) if obj["Key"].endswith(".csv")]
            logger.info(f"Found product file: {file_name}")
            if file_name:
                products_df = pd.read_csv(f"s3://{self.bucket_name}/{file_name[0]}",header=0)
                logger.info("Product file read successfully.")
                return products_df

        except Exception as e:
            logger.error(f"Error reading product file from S3: {e}")
            return None
    
    def read_file(self,file_name):
        try:
            logger.info(f"Found file: {file_name}")
            order_file_name = file_name.split("/")[-1]
            logger.info(f"Order file name: {order_file_name}")
            if file_name:
                orders_df = pd.read_csv(f"s3://{self.bucket_name}/{file_name}",header=0)
                logger.info("File read successfully.")
            
            data_validator = DataValidator(self._read_product_file(),orders_df)
            error_df = data_validator.validate_data()
            logger.info("Data validation completed.")
            return (error_df,order_file_name)

            
        except Exception as e:
            logger.error(f"Error reading file from S3: {e}")
            return None

if __name__ == "__main__":
    bucuket_name = "nmstekrt-butcamp-projct"
    file_reader = FileReader(bucuket_name)
    file_reader.read_file()

