-- =============================================
-- 高铁购票系统 SQL Server 建库建表脚本
-- =============================================

USE master;
GO

IF DB_ID('RailwayTicket') IS NOT NULL
    DROP DATABASE RailwayTicket;
GO

CREATE DATABASE RailwayTicket
    COLLATE Chinese_PRC_CI_AS;
GO

USE RailwayTicket;
GO

-- 用户表
CREATE TABLE Users (
    id            INT IDENTITY(1,1) PRIMARY KEY,
    username      NVARCHAR(50)  NOT NULL UNIQUE,
    email         NVARCHAR(100) NOT NULL UNIQUE,
    phone         NVARCHAR(20)  NOT NULL UNIQUE,
    hashed_password NVARCHAR(256) NOT NULL,
    id_card       NVARCHAR(18)  NOT NULL,
    real_name     NVARCHAR(50)  NOT NULL,
    is_active     BIT           NOT NULL DEFAULT 1,
    is_admin      BIT           NOT NULL DEFAULT 0,
    created_at    DATETIME2     NOT NULL DEFAULT GETDATE(),
    updated_at    DATETIME2     NOT NULL DEFAULT GETDATE()
);
GO

-- 乘客表（实名制，一个用户可添加多个乘客）
CREATE TABLE Passengers (
    id             INT IDENTITY(1,1) PRIMARY KEY,
    user_id        INT           NOT NULL REFERENCES Users(id),
    real_name      NVARCHAR(50)  NOT NULL,
    id_card        NVARCHAR(18)  NOT NULL,
    phone          NVARCHAR(20),
    passenger_type NVARCHAR(20)  NOT NULL DEFAULT 'adult',  -- adult/child/student/senior
    is_default     BIT           NOT NULL DEFAULT 0
);
GO

-- 车站表
CREATE TABLE Stations (
    id           INT IDENTITY(1,1) PRIMARY KEY,
    name         NVARCHAR(50)  NOT NULL UNIQUE,
    pinyin       NVARCHAR(100),
    city         NVARCHAR(50)  NOT NULL,
    province     NVARCHAR(50),
    station_code NVARCHAR(10)  UNIQUE,
    is_active    BIT           NOT NULL DEFAULT 1
);
GO

-- 列车表
CREATE TABLE Trains (
    id                    INT IDENTITY(1,1) PRIMARY KEY,
    train_number          NVARCHAR(10)  NOT NULL UNIQUE,
    train_type            NVARCHAR(5)   NOT NULL,  -- G/D/C/Z/T
    total_seats_business  INT           NOT NULL DEFAULT 0,
    total_seats_first     INT           NOT NULL DEFAULT 0,
    total_seats_second    INT           NOT NULL DEFAULT 0,
    is_active             BIT           NOT NULL DEFAULT 1
);
GO

-- 列车经停站表
CREATE TABLE TrainStops (
    id               INT IDENTITY(1,1) PRIMARY KEY,
    train_id         INT          NOT NULL REFERENCES Trains(id),
    station_id       INT          NOT NULL REFERENCES Stations(id),
    stop_order       INT          NOT NULL,
    arrive_time      NVARCHAR(5),          -- HH:MM
    depart_time      NVARCHAR(5),
    arrive_day_offset INT         NOT NULL DEFAULT 0,
    depart_day_offset INT         NOT NULL DEFAULT 0,
    distance_km      INT          NOT NULL DEFAULT 0,
    UNIQUE (train_id, stop_order),
    UNIQUE (train_id, station_id)
);
GO

-- 运营班次表
CREATE TABLE Schedules (
    id           INT IDENTITY(1,1) PRIMARY KEY,
    train_id     INT          NOT NULL REFERENCES Trains(id),
    run_date     NVARCHAR(10) NOT NULL,   -- YYYY-MM-DD
    is_cancelled BIT          NOT NULL DEFAULT 0,
    UNIQUE (train_id, run_date)
);
GO

-- 座位库存表（按区间存储余票）
CREATE TABLE SeatInventory (
    id              INT IDENTITY(1,1) PRIMARY KEY,
    schedule_id     INT            NOT NULL REFERENCES Schedules(id),
    from_stop_order INT            NOT NULL,
    to_stop_order   INT            NOT NULL,
    seat_type       NVARCHAR(20)   NOT NULL,   -- business/first/second
    total_seats     INT            NOT NULL,
    available_seats INT            NOT NULL,
    price           DECIMAL(10,2)  NOT NULL,
    UNIQUE (schedule_id, from_stop_order, to_stop_order, seat_type)
);
GO

-- 座位信息表
CREATE TABLE Seats (
    id          INT IDENTITY(1,1) PRIMARY KEY,
    train_id    INT          NOT NULL REFERENCES Trains(id),
    carriage_no INT          NOT NULL,
    seat_no     NVARCHAR(5)  NOT NULL,
    seat_type   NVARCHAR(20) NOT NULL,
    window_side NVARCHAR(5),
    UNIQUE (train_id, carriage_no, seat_no)
);
GO

-- 订单表
CREATE TABLE Orders (
    id           INT IDENTITY(1,1) PRIMARY KEY,
    order_no     NVARCHAR(30)   NOT NULL UNIQUE,
    user_id      INT            NOT NULL REFERENCES Users(id),
    total_amount DECIMAL(10,2)  NOT NULL,
    status       NVARCHAR(20)   NOT NULL DEFAULT 'pending',  -- pending/paid/cancelled/refunded
    pay_method   NVARCHAR(20),
    paid_at      DATETIME2,
    created_at   DATETIME2      NOT NULL DEFAULT GETDATE(),
    remark       NVARCHAR(500)
);
GO

-- 票明细表
CREATE TABLE Tickets (
    id              INT IDENTITY(1,1) PRIMARY KEY,
    order_id        INT            NOT NULL REFERENCES Orders(id),
    schedule_id     INT            NOT NULL REFERENCES Schedules(id),
    passenger_id    INT            NOT NULL REFERENCES Passengers(id),
    seat_id         INT            REFERENCES Seats(id),
    from_station_id INT            NOT NULL REFERENCES Stations(id),
    to_station_id   INT            NOT NULL REFERENCES Stations(id),
    seat_type       NVARCHAR(20)   NOT NULL,
    price           DECIMAL(10,2)  NOT NULL,
    ticket_no       NVARCHAR(30)   UNIQUE,
    status          NVARCHAR(20)   NOT NULL DEFAULT 'valid'  -- valid/used/refunded
);
GO

-- 索引
CREATE INDEX IX_Schedules_TrainDate ON Schedules(train_id, run_date);
CREATE INDEX IX_TrainStops_Train ON TrainStops(train_id, stop_order);
CREATE INDEX IX_SeatInventory_Schedule ON SeatInventory(schedule_id, from_stop_order, to_stop_order);
CREATE INDEX IX_Orders_User ON Orders(user_id, created_at DESC);
CREATE INDEX IX_Tickets_Order ON Tickets(order_id);
GO

PRINT '数据库建表完成';
GO
