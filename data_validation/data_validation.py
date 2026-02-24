import pandas as pd
import configparser
import boto3
from util.logger import logger
from util.email_notification import EmailSender


class DataValidator:
    def __init__(self,product_df,orders_df):
        self.product_df = product_df
        self.orders_df = orders_df
        self.config = configparser.ConfigParser()
        self.config.read('config.ini')
        self.aws_access_key = self.config["aws"]["access_key"]
        self.aws_secret_key = self.config["aws"]["secret_key"]
        self.s3 = boto3.client('s3', aws_access_key_id=self.aws_access_key, aws_secret_access_key=self.aws_secret_key)

    def validate_data(self):
        try:
            error_reason = []
            error_rows = []
            product_order_df = pd.merge(left=self.orders_df,right=self.product_df,on="product_id",how="left")
            product_order_df["order_date"] = pd.to_datetime(product_order_df["order_date"], errors='coerce')
            for field in self.orders_df.columns:
                if self.orders_df[field].isnull().any():
                    error_reason.append(f"Missing values in {field} column of order data")
            logger.info(f"Columns list{product_order_df.columns.tolist()}")
            for index,row in product_order_df.iterrows():
                if pd.isnull(row["name"]):
                    error_reason.append("Invalid product_id in order data")
                if row["sales"] != round(row["price"] * row["quantity"],2):
                    error_reason.append("Invalid sale_price in order data")
                if row["order_date"].date() > pd.Timestamp.now().date():
                    error_reason.append("Invalid order_date in order data")
                if row["city"] not in ["Mumbai", "Bangalore"]:
                    error_reason.append("Invalid city in order data")
                row["error_reason"] = "; ".join(error_reason)
                if error_reason:
                    error_rows.append(row)
                    error_reason = []
            error_df = pd.DataFrame(error_rows)
            return error_df


        except Exception as e:
            logger.error(f"Error during data validation: {e}")
            raise
