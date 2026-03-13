-- =============================================
-- 补充下午/晚上车次数据
-- 在 more_data.sql 执行之后运行此脚本
-- 现有 train_id: 1~10，station_id: 1~18
-- 站点对照：
--   1=北京南  2=天津南  3=济南西  4=南京南  5=上海虹桥
--   6=杭州东  7=广州南  8=深圳北  9=武汉   10=长沙南
--  11=成都东 12=重庆北 13=西安北 14=郑州东 15=合肥南
--  16=苏州北 17=宁波   18=厦门北
-- =============================================
USE RailwayTicket;
GO

-- =============================================
-- 1. 新增列车（16趟，覆盖下午和晚上时段）
-- =============================================
INSERT INTO Trains(train_number, train_type, total_seats_business, total_seats_first, total_seats_second) VALUES
-- 下午出发（13:00-18:00）
('G11',   'G',  32,  120,  960),   -- 北京南->天津南->济南西->南京南->上海虹桥  13:00
('G12',   'G',  32,  120,  960),   -- 上海虹桥->南京南->济南西->天津南->北京南  13:30
('G103',  'G',  32,  200, 1200),   -- 武汉->长沙南->广州南->深圳北             14:00
('G104',  'G',  32,  200, 1200),   -- 深圳北->广州南->长沙南->武汉             14:30
('G66',   'G',  32,  200, 1200),   -- 北京南->郑州东->武汉->长沙南->广州南      15:00
('G8',    'G',  32,  120,  960),   -- 上海虹桥->杭州东->宁波                   15:30
('G90',   'G',   0,  200, 1283),   -- 上海虹桥->苏州北->南京南->合肥南         16:00
('D302',  'D',   0,  200,  900),   -- 成都东->重庆北                          16:30
('G2002', 'G',  32,  120,  960),   -- 西安北->郑州东->济南西->北京南           17:00
('G88',   'G',   0,  200, 1283),   -- 广州南->厦门北                          17:30
-- 晚上出发（18:00-22:00）
('G13',   'G',  32,  120,  960),   -- 北京南->天津南->济南西->南京南->上海虹桥  18:00
('G14',   'G',  32,  120,  960),   -- 上海虹桥->南京南->济南西->天津南->北京南  18:30
('G105',  'G',  32,  200, 1200),   -- 武汉->长沙南->广州南->深圳北             19:00
('G67',   'G',  32,  200, 1200),   -- 北京南->郑州东->武汉->长沙南->广州南      20:00
('G2003', 'G',  32,  120,  960),   -- 西安北->郑州东->济南西->北京南           21:00
('D303',  'D',   0,  200,  900);   -- 成都东->重庆北                          21:30
GO

-- =============================================
-- 2. 新增经停站（train_id 11~26）
-- =============================================

-- ── 下午时段 ──────────────────────────────────────────────

-- G11 (train_id=11): 北京南->天津南->济南西->南京南->上海虹桥  13:00发
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(11, 1, 0, NULL,    '13:00', 0, 0,    0),
(11, 2, 1, '13:35', '13:37', 0, 0,  122),
(11, 3, 2, '14:40', '14:42', 0, 0,  406),
(11, 4, 3, '16:30', '16:32', 0, 0, 1023),
(11, 5, 4, '17:28', NULL,    0, 0, 1318);

-- G12 (train_id=12): 上海虹桥->南京南->济南西->天津南->北京南  13:30发
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(12, 5, 0, NULL,    '13:30', 0, 0,    0),
(12, 4, 1, '14:28', '14:30', 0, 0,  295),
(12, 3, 2, '16:18', '16:20', 0, 0,  912),
(12, 2, 3, '17:25', '17:27', 0, 0, 1196),
(12, 1, 4, '17:58', NULL,    0, 0, 1318);

-- G103 (train_id=13): 武汉->长沙南->广州南->深圳北  14:00发
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(13, 9,  0, NULL,    '14:00', 0, 0,    0),
(13, 10, 1, '15:00', '15:02', 0, 0,  330),
(13, 7,  2, '17:20', '17:22', 0, 0, 1069),
(13, 8,  3, '17:55', NULL,    0, 0, 1122);

-- G104 (train_id=14): 深圳北->广州南->长沙南->武汉  14:30发
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(14, 8,  0, NULL,    '14:30', 0, 0,    0),
(14, 7,  1, '15:05', '15:07', 0, 0,   53),
(14, 10, 2, '17:27', '17:29', 0, 0,  792),
(14, 9,  3, '18:28', NULL,    0, 0, 1122);

-- G66 (train_id=15): 北京南->郑州东->武汉->长沙南->广州南  15:00发
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(15, 1,  0, NULL,    '15:00', 0, 0,    0),
(15, 14, 1, '17:05', '17:07', 0, 0,  693),
(15, 9,  2, '18:40', '18:42', 0, 0, 1229),
(15, 10, 3, '19:38', '19:40', 0, 0, 1559),
(15, 7,  4, '21:28', NULL,    0, 0, 2298);

-- G8 (train_id=16): 上海虹桥->杭州东->宁波  15:30发
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(16, 5,  0, NULL,    '15:30', 0, 0,   0),
(16, 6,  1, '16:08', '16:10', 0, 0, 165),
(16, 17, 2, '17:02', NULL,    0, 0, 330);

-- G90 (train_id=17): 上海虹桥->苏州北->南京南->合肥南  16:00发
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(17, 5,  0, NULL,    '16:00', 0, 0,   0),
(17, 16, 1, '16:32', '16:34', 0, 0,  84),
(17, 4,  2, '17:28', '17:30', 0, 0, 301),
(17, 15, 3, '18:22', NULL,    0, 0, 456);

-- D302 (train_id=18): 成都东->重庆北  16:30发
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(18, 11, 0, NULL,    '16:30', 0, 0,   0),
(18, 12, 1, '18:00', NULL,    0, 0, 310);

-- G2002 (train_id=19): 西安北->郑州东->济南西->北京南  17:00发
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(19, 13, 0, NULL,    '17:00', 0, 0,    0),
(19, 14, 1, '18:38', '18:40', 0, 0,  510),
(19, 3,  2, '20:28', '20:30', 0, 0,  916),
(19, 1,  3, '21:48', NULL,    0, 0, 1216);

-- G88 (train_id=20): 广州南->厦门北  17:30发
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(20, 7,  0, NULL,    '17:30', 0, 0,   0),
(20, 18, 1, '20:18', NULL,    0, 0, 580);

-- ── 晚上时段 ──────────────────────────────────────────────

-- G13 (train_id=21): 北京南->天津南->济南西->南京南->上海虹桥  18:00发
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(21, 1, 0, NULL,    '18:00', 0, 0,    0),
(21, 2, 1, '18:35', '18:37', 0, 0,  122),
(21, 3, 2, '19:40', '19:42', 0, 0,  406),
(21, 4, 3, '21:30', '21:32', 0, 0, 1023),
(21, 5, 4, '22:28', NULL,    0, 0, 1318);

-- G14 (train_id=22): 上海虹桥->南京南->济南西->天津南->北京南  18:30发
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(22, 5, 0, NULL,    '18:30', 0, 0,    0),
(22, 4, 1, '19:28', '19:30', 0, 0,  295),
(22, 3, 2, '21:18', '21:20', 0, 0,  912),
(22, 2, 3, '22:25', '22:27', 0, 0, 1196),
(22, 1, 4, '22:58', NULL,    0, 0, 1318);

-- G105 (train_id=23): 武汉->长沙南->广州南->深圳北  19:00发
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(23, 9,  0, NULL,    '19:00', 0, 0,    0),
(23, 10, 1, '20:00', '20:02', 0, 0,  330),
(23, 7,  2, '22:20', '22:22', 0, 0, 1069),
(23, 8,  3, '22:55', NULL,    0, 0, 1122);

-- G67 (train_id=24): 北京南->郑州东->武汉->长沙南->广州南  20:00发（次日到广州）
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(24, 1,  0, NULL,    '20:00', 0, 0,    0),
(24, 14, 1, '22:05', '22:07', 0, 0,  693),
(24, 9,  2, '23:40', '23:42', 0, 0, 1229),
(24, 10, 3, '00:38', '00:40', 1, 1, 1559),
(24, 7,  4, '02:28', NULL,    1, 1, 2298);

-- G2003 (train_id=25): 西安北->郑州东->济南西->北京南  21:00发（次日到北京）
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(25, 13, 0, NULL,    '21:00', 0, 0,    0),
(25, 14, 1, '22:38', '22:40', 0, 0,  510),
(25, 3,  2, '00:28', '00:30', 1, 1,  916),
(25, 1,  3, '01:48', NULL,    1, 1, 1216);

-- D303 (train_id=26): 成都东->重庆北  21:30发
INSERT INTO TrainStops(train_id, station_id, stop_order, arrive_time, depart_time, arrive_day_offset, depart_day_offset, distance_km) VALUES
(26, 11, 0, NULL,    '21:30', 0, 0,   0),
(26, 12, 1, '23:00', NULL,    0, 0, 310);
GO

-- =============================================
-- 3. 为所有新列车生成未来14天班次
-- =============================================
DECLARE @i INT = 0;
WHILE @i < 14
BEGIN
    DECLARE @date NVARCHAR(10) = CONVERT(NVARCHAR(10), DATEADD(DAY, @i, GETDATE()), 23);
    INSERT INTO Schedules(train_id, run_date) VALUES
    (11,@date),(12,@date),(13,@date),(14,@date),(15,@date),(16,@date),
    (17,@date),(18,@date),(19,@date),(20,@date),(21,@date),(22,@date),
    (23,@date),(24,@date),(25,@date),(26,@date);
    SET @i = @i + 1;
END
GO

-- =============================================
-- 4. 初始化余票库存
-- =============================================

-- G11: 北京南->上海虹桥 全程 & 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'business', 32,  32, 1748.00 FROM Schedules WHERE train_id=11;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'first',   120, 120,  933.00 FROM Schedules WHERE train_id=11;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'second',  960, 960,  553.00 FROM Schedules WHERE train_id=11;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'business', 32,  32, 1383.50 FROM Schedules WHERE train_id=11;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'first',   120, 120,  739.50 FROM Schedules WHERE train_id=11;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'second',  960, 960,  438.00 FROM Schedules WHERE train_id=11;

-- G12: 上海虹桥->北京南 全程 & 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'business', 32,  32, 1748.00 FROM Schedules WHERE train_id=12;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'first',   120, 120,  933.00 FROM Schedules WHERE train_id=12;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'second',  960, 960,  553.00 FROM Schedules WHERE train_id=12;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'first',   120, 120,  739.50 FROM Schedules WHERE train_id=12;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'second',  960, 960,  438.00 FROM Schedules WHERE train_id=12;

-- G103: 武汉->深圳北 全程 & 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'business', 32,  32,  933.00 FROM Schedules WHERE train_id=13;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'first',   200, 200,  498.50 FROM Schedules WHERE train_id=13;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'second', 1200,1200,  307.00 FROM Schedules WHERE train_id=13;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'business', 32,  32,  868.00 FROM Schedules WHERE train_id=13;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'first',   200, 200,  463.00 FROM Schedules WHERE train_id=13;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'second', 1200,1200,  285.50 FROM Schedules WHERE train_id=13;

-- G104: 深圳北->武汉 全程 & 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'business', 32,  32,  933.00 FROM Schedules WHERE train_id=14;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'first',   200, 200,  498.50 FROM Schedules WHERE train_id=14;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'second', 1200,1200,  307.00 FROM Schedules WHERE train_id=14;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'first',   200, 200,  463.00 FROM Schedules WHERE train_id=14;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'second', 1200,1200,  285.50 FROM Schedules WHERE train_id=14;

-- G66: 北京南->广州南 全程 & 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'business', 32,  32, 2631.00 FROM Schedules WHERE train_id=15;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'first',   200, 200, 1400.50 FROM Schedules WHERE train_id=15;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'second', 1200,1200,  862.00 FROM Schedules WHERE train_id=15;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'business', 32,  32, 1190.00 FROM Schedules WHERE train_id=15;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'first',   200, 200,  634.50 FROM Schedules WHERE train_id=15;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'second', 1200,1200,  389.50 FROM Schedules WHERE train_id=15;

-- G8: 上海虹桥->宁波 全程 & 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'business', 32,  32,  210.00 FROM Schedules WHERE train_id=16;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'first',   120, 120,   89.50 FROM Schedules WHERE train_id=16;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'second',  960, 960,   54.50 FROM Schedules WHERE train_id=16;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'business', 32,  32,  175.00 FROM Schedules WHERE train_id=16;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'first',   120, 120,   73.00 FROM Schedules WHERE train_id=16;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'second',  960, 960,   45.00 FROM Schedules WHERE train_id=16;

-- G90: 上海虹桥->合肥南 全程 & 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'first',  200, 200, 185.50 FROM Schedules WHERE train_id=17;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'second',1283,1283, 114.50 FROM Schedules WHERE train_id=17;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'first',  200, 200, 134.50 FROM Schedules WHERE train_id=17;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'second',1283,1283,  82.50 FROM Schedules WHERE train_id=17;

-- D302: 成都东->重庆北
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'first',  200, 200, 158.00 FROM Schedules WHERE train_id=18;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'second', 900, 900,  97.50 FROM Schedules WHERE train_id=18;

-- G2002: 西安北->北京南 全程 & 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'business', 32,  32,  868.00 FROM Schedules WHERE train_id=19;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'first',   120, 120,  463.00 FROM Schedules WHERE train_id=19;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'second',  960, 960,  279.00 FROM Schedules WHERE train_id=19;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'business', 32,  32,  373.50 FROM Schedules WHERE train_id=19;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'first',   120, 120,  199.00 FROM Schedules WHERE train_id=19;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'second',  960, 960,  122.00 FROM Schedules WHERE train_id=19;

-- G88: 广州南->厦门北
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'first',  200, 200, 329.50 FROM Schedules WHERE train_id=20;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'second',1283,1283, 203.00 FROM Schedules WHERE train_id=20;

-- G13: 北京南->上海虹桥 晚上 全程 & 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'business', 32,  32, 1748.00 FROM Schedules WHERE train_id=21;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'first',   120, 120,  933.00 FROM Schedules WHERE train_id=21;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'second',  960, 960,  553.00 FROM Schedules WHERE train_id=21;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'first',   120, 120,  739.50 FROM Schedules WHERE train_id=21;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'second',  960, 960,  438.00 FROM Schedules WHERE train_id=21;

-- G14: 上海虹桥->北京南 晚上 全程 & 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'business', 32,  32, 1748.00 FROM Schedules WHERE train_id=22;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'first',   120, 120,  933.00 FROM Schedules WHERE train_id=22;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'second',  960, 960,  553.00 FROM Schedules WHERE train_id=22;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'first',   120, 120,  739.50 FROM Schedules WHERE train_id=22;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'second',  960, 960,  438.00 FROM Schedules WHERE train_id=22;

-- G105: 武汉->深圳北 晚上 全程 & 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'business', 32,  32,  933.00 FROM Schedules WHERE train_id=23;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'first',   200, 200,  498.50 FROM Schedules WHERE train_id=23;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'second', 1200,1200,  307.00 FROM Schedules WHERE train_id=23;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'first',   200, 200,  463.00 FROM Schedules WHERE train_id=23;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'second', 1200,1200,  285.50 FROM Schedules WHERE train_id=23;

-- G67: 北京南->广州南 晚上 全程 & 区段
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'business', 32,  32, 2631.00 FROM Schedules WHERE train_id=24;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'first',   200, 200, 1400.50 FROM Schedules WHERE train_id=24;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 4, 'second', 1200,1200,  862.00 FROM Schedules WHERE train_id=24;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'first',   200, 200,  634.50 FROM Schedules WHERE train_id=24;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 2, 'second', 1200,1200,  389.50 FROM Schedules WHERE train_id=24;

-- G2003: 西安北->北京南 晚上 全程
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'business', 32,  32,  868.00 FROM Schedules WHERE train_id=25;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'first',   120, 120,  463.00 FROM Schedules WHERE train_id=25;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 3, 'second',  960, 960,  279.00 FROM Schedules WHERE train_id=25;

-- D303: 成都东->重庆北 晚上
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'first',  200, 200, 158.00 FROM Schedules WHERE train_id=26;
INSERT INTO SeatInventory(schedule_id, from_stop_order, to_stop_order, seat_type, total_seats, available_seats, price)
SELECT id, 0, 1, 'second', 900, 900,  97.50 FROM Schedules WHERE train_id=26;
GO

PRINT '下午/晚上车次数据添加完成！';
PRINT '新增列车16趟：G11/G12/G103/G104/G66/G8/G90/D302/G2002/G88（下午）';
PRINT '           G13/G14/G105/G67/G2003/D303（晚上）';
PRINT '班次覆盖未来14天，请在管理后台执行「一键生成全部座位数据」';
GO
