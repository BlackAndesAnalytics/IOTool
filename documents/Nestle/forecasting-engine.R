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

forecast_ma_7 <- data.frame()
forecast_ma_30 <- data.frame()
forecast_cum_ma_7 <- data.frame()
forecast_cum_ma_30 <- data.frame()
forecast_ets_7 <- data.frame()
forecast_ets_30 <- data.frame()
forecast_perfect <- data.frame()

df_metric_ma_7 <- data.frame()
df_metric_ma_30 <- data.frame()
df_metric_cum_ma_7 <- data.frame()
df_metric_cum_ma_30 <- data.frame()
df_metric_ets_7 <- data.frame()
df_metric_ets_30 <- data.frame()
df_metric_perfect <- data.frame()

forecast_df <- data.frame()

movingAverage_forecast <- function(data, n){
  len_data <- length(data)
  forecast <- rep(0, len_data)
  for (i in 1:(len_data-1)){
    if (i %% n == 0 ) {
      forecast[(i+1):min(i+n,len_data)] <- mean(data[(i-n+1):i])
    }
  }
  return(forecast)
}

cumulative_forecast <- function(data, n){
  len_data <- length(data)
  forecast <- rep(0, len_data)
  for (i in 1:(len_data-1)){
    if (i %% n == 0) {
      forecast[(i+1):min(i+n,len_data)] <- mean(data[1:i])
    }
  }
  return(forecast)
}

ets_forecast <- function(data, n){
  len_data <- length(data)
  forecast <- rep(0, len_data)
  for (i in 1:(len_data-1)){
    if (i %% n == 0) {
      forecast[(i+1):min(i+n,len_data)] <- c(predict(ets(data[1:i]),h=min(n,len_data-i))$mean)
    }
  }
  return(forecast)
}


wmape_bias <- function(dates, actual, forecast){
  temp_df <- tibble(date = dates, actual=actual, forecast=forecast)
  agg_temp_df <- temp_df%>%
    mutate(month=month(date), year = year(date))%>%
    select(month,year,actual,forecast)%>%
    group_by(month,year)%>%
    summarise(total_actual= sum(actual) ,total_forecast = sum(forecast))%>%
    filter(total_actual != 0)
  
  bias <- sum(agg_temp_df$total_forecast - agg_temp_df$total_actual)/ sum(agg_temp_df$total_actual)
  mape <- MAPE(agg_temp_df$total_actual,agg_temp_df$total_forecast)
  wmape <- sum(abs(agg_temp_df$total_forecast - agg_temp_df$total_actual))/ sum(agg_temp_df$total_actual)
  
  return(c(bias,mape,wmape))
}

for (i in list_items){
  clean_data <- data%>%
    filter(code==i)%>%
    select(ds,y)%>%
    group_by(ds)%>%
    summarise(y=sum(y),.groups='drop')%>%
    complete(ds=range_sales)%>%
    mutate(y = replace_na(y, 0),ds=as.Date(ds))
  
  moving_average_7 <- movingAverage_forecast(clean_data$y,7)
  metric_ma_7 <- wmape_bias(clean_data$ds, clean_data$y, moving_average_7)
  
  moving_average_30 <- movingAverage_forecast(clean_data$y,30)
  metric_ma_30 <- wmape_bias(clean_data$ds, clean_data$y, moving_average_30)
  
  cum_moving_average_7 <- cumulative_forecast(clean_data$y,7)
  metric_cum_ma_7 <- wmape_bias(clean_data$ds, clean_data$y, cum_moving_average_7)
  
  cum_moving_average_30 <- cumulative_forecast(clean_data$y,30)
  metric_cum_ma_30 <- wmape_bias(clean_data$ds, clean_data$y, cum_moving_average_30)
  
  ets_7 <- ets_forecast(clean_data$y,7)
  metric_ets_7 <- wmape_bias(clean_data$ds, clean_data$y, ets_7)
  
  ets_30 <- ets_forecast(clean_data$y,30)
  metric_ets_30 <- wmape_bias(clean_data$ds, clean_data$y, ets_30)
  
  perfect_forecast <- clean_data$y
  metric_perfect <- wmape_bias(clean_data$ds, clean_data$y, perfect_forecast)

    
  temp_forecast_ma_7 = tibble(code = i, date = range_sales, forecast=moving_average_7) 
  forecast_ma_7 <- rbind(forecast_ma_7, temp_forecast_ma_7)
  
  temp_forecast_ma_30 = tibble(code = i, date = range_sales, forecast=moving_average_30) 
  forecast_ma_30 <- rbind(forecast_ma_30, temp_forecast_ma_30)
  
  temp_forecast_cum_ma_7 = tibble(code = i, date = range_sales, forecast=cum_moving_average_7) 
  forecast_cum_ma_7 <- rbind(forecast_cum_ma_7, temp_forecast_cum_ma_7)
  
  temp_forecast_cum_ma_30 = tibble(code = i, date = range_sales, forecast=cum_moving_average_30) 
  forecast_cum_ma_30 <- rbind(forecast_cum_ma_30, temp_forecast_cum_ma_30)
  
  temp_forecast_ets_7 = tibble(code = i, date = range_sales, forecast=ets_7) 
  forecast_ets_7 <- rbind(forecast_ets_7, temp_forecast_ets_7)
  
  temp_forecast_ets_30 = tibble(code = i, date = range_sales, forecast=ets_30) 
  forecast_ets_30 <- rbind(forecast_ets_30, temp_forecast_ets_30)
  
  temp_forecast_perfect = tibble(code = i, date = range_sales, forecast=perfect_forecast) 
  forecast_perfect <- rbind(forecast_perfect, temp_forecast_perfect)
  
  
  temp_metric_ma_7 = tibble(code = i, bias = metric_ma_7[1], mape = metric_ma_7[2], wmape = metric_ma_7[3])
  df_metric_ma_7 <- rbind(df_metric_ma_7, temp_metric_ma_7)
  
  temp_metric_ma_30 = tibble(code = i, bias = metric_ma_30[1], mape = metric_ma_30[2], wmape = metric_ma_30[3])
  df_metric_ma_30 <- rbind(df_metric_ma_30, temp_metric_ma_30)
  
  temp_metric_cum_ma_7 = tibble(code = i, bias = metric_cum_ma_7[1], mape = metric_cum_ma_7[2], wmape = metric_cum_ma_7[3])
  df_metric_cum_ma_7 <- rbind(df_metric_cum_ma_7, temp_metric_cum_ma_7)
  
  temp_metric_cum_ma_30 = tibble(code = i, bias = metric_cum_ma_30[1], mape = metric_cum_ma_30[2], wmape = metric_cum_ma_30[3])
  df_metric_cum_ma_30 <- rbind(df_metric_cum_ma_30, temp_metric_cum_ma_30)
  
  temp_metric_ets_7 = tibble(code = i, bias = metric_ets_7[1], mape = metric_ets_7[2], wmape = metric_ets_7[3])
  df_metric_ets_7 <- rbind(df_metric_ets_7, temp_metric_ets_7)
  
  temp_metric_ets_30 = tibble(code = i, bias = metric_ets_30[1], mape = metric_ets_30[2], wmape = metric_ets_30[3])
  df_metric_ets_30 <- rbind(df_metric_ets_30, temp_metric_ets_30)
  
  temp_metric_perfect = tibble(code = i, bias = metric_perfect[1], mape = metric_perfect[2], wmape = metric_perfect[3])
  df_metric_perfect <- rbind(df_metric_perfect, temp_metric_perfect)
  
}

write.csv(forecast_ma_7,"forecast/forecast_ma7.csv",row.names = FALSE)
write.csv(forecast_ma_30,"forecast/forecast_ma_30.csv",row.names = FALSE)
write.csv(forecast_cum_ma_7,"forecast/forecast_cum_ma_7.csv",row.names = FALSE)
write.csv(forecast_cum_ma_30,"forecast/forecast_cum_ma_30.csv",row.names = FALSE)
write.csv(forecast_ets_7,"forecast/forecast_ets_7.csv",row.names = FALSE)
write.csv(forecast_ets_30,"forecast/forecast_ets_30.csv",row.names = FALSE)
write.csv(forecast_perfect,"forecast/forecast_perfect.csv",row.names = FALSE)

