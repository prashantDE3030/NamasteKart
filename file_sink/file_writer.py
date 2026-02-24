import boto3
from datetime import datetime
import configparser
from util.email_notification import EmailSender
from util.logger import logger
from io import StringIO
import pandas as pd

class FileWriter:
    def __init__(self,bucket_name):
        self.bucket_name=bucket_name
        self.config = configparser.ConfigParser()
        self.config.read('config.ini')
        self.aws_access_key = self.config["aws"]["access_key"]
        self.aws_secret_key = self.config["aws"]["secret_key"]
        self.s3 = boto3.client('s3', aws_access_key_id=self.aws_access_key, aws_secret_access_key=self.aws_secret_key)

    def write_file(self,error_df,file_name):
        try:
            csv_buffer = StringIO()
            logger.info(f"Writing error file for {file_name} to S3.")
            error_df.to_csv(csv_buffer, index=False)
            error_file_name = f"rejected_files/{datetime.now().strftime('%Y%m%d')}/error_{file_name}"
            logger.info(f"Writing error file {error_file_name} to S3.")
            self.s3.put_object(Body=csv_buffer.getvalue(), Bucket=self.bucket_name, Key=error_file_name)
            logger.info(f"Error file {error_file_name} uploaded to S3 successfully.")
        except Exception as e:
            logger.error(f"Error writing file to S3: {e}")
    
    def move_rejected_file(self,file_name):
        try:
            rejected_file_name = f"rejected_files/{datetime.now().strftime('%Y%m%d')}/{file_name}"
            self.s3.copy_object(Bucket=self.bucket_name, CopySource={'Bucket': self.bucket_name, 'Key': f"incoming_files/{datetime.now().strftime('%Y%m%d')}/{file_name}"}, Key=rejected_file_name)
            self.s3.delete_object(Bucket=self.bucket_name, Key=f"incoming_files/{datetime.now().strftime('%Y%m%d')}/{file_name}")
            logger.info(f"File {file_name} moved to rejected folder successfully.")
        except Exception as e:
            logger.error(f"Error moving file to rejected folder: {e}")
    
    def move_processed_file(self,file_name):
        try:
            processed_file_name = f"success_files/{datetime.now().strftime('%Y%m%d')}/{file_name}"
            self.s3.copy_object(Bucket=self.bucket_name, CopySource={'Bucket': self.bucket_name, 'Key': f"incoming_files/{datetime.now().strftime('%Y%m%d')}/{file_name}"}, Key=processed_file_name)
            self.s3.delete_object(Bucket=self.bucket_name, Key=f"incoming_files/{datetime.now().strftime('%Y%m%d')}/{file_name}")
            logger.info(f"File {file_name} moved to success folder successfully.")
        except Exception as e:
            logger.error(f"Error moving file to success folder: {e}")