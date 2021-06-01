library(tidyverse)
library(lubridate)
library(forecast)
library(xts)
library(smooth)

data <- read.csv("sales.csv")
colnames(data) <- c("code","ds","y")
data$ds <- dmy(data$ds)

length_ma <- 7
list_items <- unique(data$code)

range_sales <- seq.Date(from= min(data$ds),to= max(data$ds), by="day")

forecast_df <- data.frame()

i <- 123456806
for (i in list_items){
  clean_data <- data%>%
    filter(code==i)%>%
    select(ds,y)%>%
    group_by(ds)%>%
    summarise(y=sum(y),.groups='drop')%>%
    complete(ds=range_sales)%>%
    mutate(y = replace_na(y, 0),ds=as.Date(ds))
  
  data_xts <- xts(x=clean_data$y,order.by = clean_data$ds)
  ts_data <- as.ts(data_xts)
  moving_average <- sma(ts_data,order=length_ma,h=length_ma,cumulative=TRUE)
  temp_forecast_df = tibble(code = i, date = range_sales, forecast=moving_average$fitted) 
  forecast_df <- rbind(forecast_df, temp_forecast_df)
}

write.csv(forecast_df,"forecast.csv",row.names = FALSE)
