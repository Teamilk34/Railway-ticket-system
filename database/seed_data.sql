USE RailwayTicket;
GO

-- 插入测试管理员（密码: admin123）
INSERT INTO Users(username, email, phone, hashed_password, id_card, real_name, is_admin)
VALUES ('admin', 'admin@rail.cn', '13800000000',
        '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW',  -- admin123
        '110101199001011234', '管理员', 1);

-- 插入测试用户（密码: test123456）
INSERT INTO Users(username, email, phone, hashed_password, id_card, real_name)
VALUES ('testuser', 'test@rail.cn', '13900000001',
        '$2b$12$LCalYBNQdKmBKFBKMoLGzuhVfIbL4dS.LqfBuuD9rFYNLYEsS3hgC',  -- test123456
        '310101199505051234', '张三');

-- 车站数据
INSERT INTO Stations(name, pinyin, city, province, station_code) VALUES
('北京南', 'beijing nan', '北京', '北京', 'VNP'),
('天津南', 'tianjin nan', '天津', '天津', 'TJP'),
('济南西', 'jinan xi', '济南', '山东', 'JNW'),
('南京南', 'nanjing nan', '南京', '江苏', 'NJH'),
('上海虹桥', 'shanghai hongqiao', '上海', '上海', 'AOH'),
('杭州东', 'hangzhou dong', '杭州', '浙江', 'HGH'),
('广州南', 'guangzhou nan', '广州', '广东', 'IZQ'),
('深圳北', 'shenzhen bei', '深圳', '广东', 'IOQ'),
('武汉', 'wuhan', '武汉', '湖北', 'WUH'),
('长沙南', 'changsha nan', '长沙', '湖南', 'CSQ');

-- 列车数据
INSERT INTO Trains(train_number, train_type, total_seats_business, total_seats_first, total_seats_second) VALUES
('G1', 'G', 32, 120, 960),
('G2', 'G', 32, 120, 960),
('G101', 'G', 32, 200, 1200),
('G102', 'G', 32, 200, 1200);

-- G1 经停站：北京南->天津南->济南西->南京南->上海虹桥
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(1, 1, 0, NULL, '09:00', 0, 0, 0),
(1, 2, 1, '09:35', '09:37', 0, 0, 122),
(1, 3, 2, '10:40', '10:42', 0, 0, 406),
(1, 4, 3, '12:30', '12:32', 0, 0, 1023),
(1, 5, 4, '13:28', NULL, 0, 0, 1318);

-- G2 回程：上海虹桥->南京南->济南西->天津南->北京南
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(2, 5, 0, NULL, '09:00', 0, 0, 0),
(2, 4, 1, '09:58', '10:00', 0, 0, 295),
(2, 3, 2, '11:48', '11:50', 0, 0, 912),
(2, 2, 3, '12:55', '12:57', 0, 0, 1196),
(2, 1, 4, '13:28', NULL, 0, 0, 1318);

-- G101 武汉->长沙南->广州南->深圳北
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(3, 9, 0, NULL, '08:00', 0, 0, 0),
(3, 10, 1, '09:00', '09:02', 0, 0, 330),
(3, 7, 2, '11:20', '11:22', 0, 0, 1069),
(3, 8, 3, '11:55', NULL, 0, 0, 1122);

-- 插入未来7天的班次
DECLARE @i INT = 0;
WHILE @i < 7
BEGIN
    DECLARE @date NVARCHAR(10) = CONVERT(NVARCHAR(10), DATEADD(DAY, @i, GETDATE()), 23);
    INSERT INTO Schedules(train_id, run_date) VALUES (1, @date), (2, @date), (3, @date), (4, @date);
    SET @i = @i + 1;
END

-- 库存初始化（以G1第一天为例，全区间）
-- 北京南(0)->上海虹桥(4): 全程
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'business', 32, 32, 1748.00 FROM Schedules WHERE train_id=1;

INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'first', 120, 120, 933.00 FROM Schedules WHERE train_id=1;

INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'second', 960, 960, 553.00 FROM Schedules WHERE train_id=1;

-- 北京南->南京南 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'business', 32, 32, 1383.50 FROM Schedules WHERE train_id=1;

INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'first', 120, 120, 739.50 FROM Schedules WHERE train_id=1;

INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'second', 960, 960, 438.00 FROM Schedules WHERE train_id=1;

PRINT '测试数据插入完成';
GO
