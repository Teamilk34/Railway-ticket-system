-- =============================================
-- 补充测试数据脚本（在已有数据基础上追加）
-- 在SSMS中执行此脚本
-- =============================================
USE RailwayTicket;
GO

-- =============================================
-- 1. 新增车站（新增8个主要城市）
-- =============================================
INSERT INTO Stations(name, pinyin, city, province, station_code) VALUES
('成都东',   'chengdu dong',    '成都', '四川',   'ICW'),
('重庆北',   'chongqing bei',   '重庆', '重庆',   'CQW'),
('西安北',   'xian bei',        '西安', '陕西',   'XAY'),
('郑州东',   'zhengzhou dong',  '郑州', '河南',   'ZZF'),
('合肥南',   'hefei nan',       '合肥', '安徽',   'HFW'),
('苏州北',   'suzhou bei',      '苏州', '江苏',   'SZH'),
('宁波',     'ningbo',          '宁波', '浙江',   'NGH'),
('厦门北',   'xiamen bei',      '厦门', '福建',   'XMN');
GO

-- =============================================
-- 2. 新增列车（增加6趟列次，覆盖更多路线）
-- =============================================
INSERT INTO Trains(train_number, train_type, total_seats_business, total_seats_first, total_seats_second) VALUES
('G7',   'G', 32,  120,  960),   -- 上海虹桥->杭州东->宁波
('G65',  'G', 32,  200, 1200),   -- 北京南->郑州东->武汉->长沙南->广州南
('G89',  'G',  0,  200, 1283),   -- 上海虹桥->苏州北->南京南->合肥南
('D301', 'D',  0,  200,  900),   -- 成都东->重庆北
('G2001','G', 32,  120,  960),   -- 西安北->郑州东->济南西->北京南
('G87',  'G',  0,  200, 1283);   -- 广州南->厦门北
GO

-- =============================================
-- 3. 新增经停站
-- =============================================

-- G7: 上海虹桥(5)->杭州东(6)->宁波(17)
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(5,  5,  0, NULL,    '08:00', 0, 0,   0),
(5,  6,  1, '08:38', '08:40', 0, 0, 165),
(5, 17,  2, '09:32', NULL,    0, 0, 330);

-- G65: 北京南(1)->郑州东(14)->武汉(9)->长沙南(10)->广州南(7)
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(6,  1,  0, NULL,    '08:00', 0, 0,    0),
(6, 14,  1, '10:05', '10:07', 0, 0,  693),
(6,  9,  2, '11:40', '11:42', 0, 0, 1229),
(6, 10,  3, '12:38', '12:40', 0, 0, 1559),
(6,  7,  4, '14:28', NULL,    0, 0, 2298);

-- G89: 上海虹桥(5)->苏州北(16)->南京南(4)->合肥南(15)
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(7,  5,  0, NULL,    '07:30', 0, 0,   0),
(7, 16,  1, '08:02', '08:04', 0, 0,  84),
(7,  4,  2, '08:58', '09:00', 0, 0, 301),
(7, 15,  3, '09:52', NULL,    0, 0, 456);

-- D301: 成都东(13)->重庆北(14... 注意用正确station_id)
-- 成都东 id=11, 重庆北 id=12, 西安北 id=13, 郑州东 id=14, 合肥南 id=15, 苏州北 id=16, 宁波 id=17, 厦门北 id=18
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(8, 11,  0, NULL,    '09:00', 0, 0,   0),
(8, 12,  1, '10:30', NULL,    0, 0, 310);

-- G2001: 西安北(13)->郑州东(14)->济南西(3)->北京南(1)
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(9, 13,  0, NULL,    '07:00', 0, 0,    0),
(9, 14,  1, '08:38', '08:40', 0, 0,  510),
(9,  3,  2, '10:28', '10:30', 0, 0,  916),
(9,  1,  3, '11:48', NULL,    0, 0, 1216);

-- G87: 广州南(7)->厦门北(18)
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(10,  7,  0, NULL,    '10:00', 0, 0,   0),
(10, 18,  1, '12:48', NULL,    0, 0, 580);
GO

-- =============================================
-- 4. 为新列车生成未来14天班次
-- =============================================
DECLARE @i INT = 0;
WHILE @i < 14
BEGIN
    DECLARE @date NVARCHAR(10) = CONVERT(NVARCHAR(10), DATEADD(DAY, @i, GETDATE()), 23);
    -- 新增列车 train_id 5~10
    INSERT INTO Schedules(train_id, run_date)
    VALUES (5,@date),(6,@date),(7,@date),(8,@date),(9,@date),(10,@date);
    SET @i = @i + 1;
END
GO

-- 同时为原有列车(1~4)补充未来8~14天班次
DECLARE @j INT = 7;
WHILE @j < 14
BEGIN
    DECLARE @date2 NVARCHAR(10) = CONVERT(NVARCHAR(10), DATEADD(DAY, @j, GETDATE()), 23);
    INSERT INTO Schedules(train_id, run_date)
    VALUES (1,@date2),(2,@date2),(3,@date2),(4,@date2);
    SET @j = @j + 1;
END
GO

-- =============================================
-- 5. 为所有新班次初始化余票库存
-- =============================================

-- G7: 上海虹桥->宁波 全程
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'first',  200, 200, 89.50  FROM Schedules WHERE train_id=5;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'second', 960, 960, 54.50  FROM Schedules WHERE train_id=5;

-- G7: 上海虹桥->杭州东 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'first',  200, 200, 73.00  FROM Schedules WHERE train_id=5;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'second', 960, 960, 45.00  FROM Schedules WHERE train_id=5;

-- G65: 北京南->广州南 全程
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'business', 32,  32,  2631.00 FROM Schedules WHERE train_id=6;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'first',   200, 200, 1400.50 FROM Schedules WHERE train_id=6;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'second', 1200,1200,  862.00 FROM Schedules WHERE train_id=6;

-- G65: 北京南->武汉 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'business', 32,  32,  1190.00 FROM Schedules WHERE train_id=6;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'first',   200, 200,  634.50  FROM Schedules WHERE train_id=6;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'second', 1200,1200,  389.50  FROM Schedules WHERE train_id=6;

-- G65: 郑州东->广州南 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 1, 4, 'business', 32,  32,  1638.00 FROM Schedules WHERE train_id=6;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 1, 4, 'first',   200, 200,  872.00  FROM Schedules WHERE train_id=6;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 1, 4, 'second', 1200,1200,  536.00  FROM Schedules WHERE train_id=6;

-- G89: 上海虹桥->合肥南 全程
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'first',  200, 200, 185.50 FROM Schedules WHERE train_id=7;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'second',1283,1283, 114.50 FROM Schedules WHERE train_id=7;

-- G89: 上海虹桥->南京南 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'first',  200, 200, 134.50 FROM Schedules WHERE train_id=7;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'second',1283,1283,  82.50 FROM Schedules WHERE train_id=7;

-- D301: 成都东->重庆北
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'first',  200, 200, 158.00 FROM Schedules WHERE train_id=8;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'second', 900, 900,  97.50 FROM Schedules WHERE train_id=8;

-- G2001: 西安北->北京南 全程
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'business', 32,  32,  868.00 FROM Schedules WHERE train_id=9;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'first',   120, 120,  463.00 FROM Schedules WHERE train_id=9;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'second',  960, 960,  279.00 FROM Schedules WHERE train_id=9;

-- G2001: 西安北->郑州东 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'business', 32,  32,  373.50 FROM Schedules WHERE train_id=9;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'first',   120, 120,  199.00 FROM Schedules WHERE train_id=9;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'second',  960, 960,  122.00 FROM Schedules WHERE train_id=9;

-- G87: 广州南->厦门北
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'business', 32,  32,  618.00 FROM Schedules WHERE train_id=10;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'first',   200, 200,  329.50 FROM Schedules WHERE train_id=10;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'second', 1283,1283,  203.00 FROM Schedules WHERE train_id=10;

-- =============================================
-- 6. 为G2、G102补充库存（原来缺少）
-- =============================================
-- G2: 上海虹桥->北京南 全程
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'business', 32,  32,  1748.00 FROM Schedules WHERE train_id=2;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'first',   120, 120,   933.00 FROM Schedules WHERE train_id=2;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'second',  960, 960,   553.00 FROM Schedules WHERE train_id=2;

-- G101: 武汉->深圳北 全程
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'business', 32,  32,   933.00 FROM Schedules WHERE train_id=3;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'first',   200, 200,   498.50 FROM Schedules WHERE train_id=3;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'second', 1200,1200,   307.00 FROM Schedules WHERE train_id=3;

-- G101: 武汉->广州南 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'business', 32,  32,   868.00 FROM Schedules WHERE train_id=3;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'first',   200, 200,   463.00 FROM Schedules WHERE train_id=3;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'second', 1200,1200,   285.50 FROM Schedules WHERE train_id=3;

PRINT '补充测试数据完成！';
PRINT '新增车站: 成都东、重庆北、西安北、郑州东、合肥南、苏州北、宁波、厦门北';
PRINT '新增列车: G7、G65、G89、D301、G2001、G87';
PRINT '班次覆盖未来14天';
GO
