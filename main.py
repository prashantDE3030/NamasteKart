from data_ingesation.file_reader import FileReader
from file_sink.file_writer import FileWriter
from util.logger import logger
from util.email_notification import EmailSender
from datetime import datetime
import configparser
import boto3

def main():
    failed_counter = 0
    success_counter = 0
    config = configparser.ConfigParser()
    config.read('config.ini')
    bucket_name = "nmstekrt-butcamp-projct"
    prefix = "incoming_files/"
    aws_access_key = config["aws"]["access_key"]
    aws_secret_key = config["aws"]["secret_key"]
    s3 = boto3.client('s3', aws_access_key_id=aws_access_key, aws_secret_access_key=aws_secret_key)

    aws_response = s3.list_objects_v2(Bucket=bucket_name,Prefix=prefix)
    if aws_response.get('Contents') is None:
        subject = f"validation email {datetime.now().strftime('%Y-%m-%d')}"
        body = f"No files found in the S3 bucket for {datetime.now().strftime('%Y-%m-%d')}."
        to_email = "prashant.mishra1491@gmail.com"
        logger.info("No files found in the S3 bucket.")
        EmailSender().send_email(to_email, subject, body)
    
    else:
        logger.info(f"Total files found in S3 bucket: {len(aws_response.get('Contents',[]))}")
        for obj in aws_response.get('Contents',[]):
            
            if obj["Key"].endswith(".csv"):
                file_name = obj["Key"]
                file_reader = FileReader(bucket_name)
                error_df,order_file_name = file_reader.read_file(file_name)
                if error_df is not None and not error_df.empty:
                    file_writer = FileWriter(bucket_name)
                    file_writer.write_file(error_df,order_file_name)
                    file_writer.move_rejected_file(order_file_name)
                    failed_counter += 1
                else:
                    file_writer = FileWriter(bucket_name)
                    file_writer.move_processed_file(order_file_name)
                    success_counter += 1
        subject = f"validation email {datetime.now().strftime('%Y-%m-%d')}"
        body = f"Total {success_counter + failed_counter} incoming files processed.\n{success_counter} files processed successfully.\n{failed_counter} files failed validation and moved to rejected folder."
        to_email = "prashant.mishra1491@gmail.com"
        EmailSender().send_email(to_email, subject, body)
        logger.info("Final validation email sent.")

if __name__ == "__main__":
    main()