-- =============================================
-- 座位数据生成脚本
-- 根据 Trains 表中的座位配置，为所有列车生成 Seats 实体座位记录
-- 在SSMS中执行此脚本（幂等，可重复执行）
-- =============================================
USE RailwayTicket;
GO

-- 清除已有座位数据（避免重复）
DELETE FROM Seats;
GO

-- =============================================
-- 存储过程：为一辆列车生成座位
-- 布局规则（高铁标准）：
--   商务座：每排 A/C/F（3座），每节车厢8排 = 24座；最后一节按剩余座位数补
--   一等座：每排 A/C/D/F（4座），每节车厢13排 = 52座
--   二等座：每排 A/B/C/D/F（5座），每节车厢17排 = 85座
-- 车厢编号从 1 开始顺序排列（商务->一等->二等）
-- =============================================
CREATE OR ALTER PROCEDURE sp_GenerateSeats
    @train_id INT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @total_business INT, @total_first INT, @total_second INT;
    DECLARE @carriage INT = 1;
    DECLARE @row INT, @col NVARCHAR(2), @seat_no NVARCHAR(5), @window_side NVARCHAR(5);
    DECLARE @remaining INT, @rows_in_carriage INT, @seats_per_row INT;
    DECLARE @placed INT;

    SELECT
        @total_business = total_seats_business,
        @total_first    = total_seats_first,
        @total_second   = total_seats_second
    FROM Trains WHERE id = @train_id;

    -- ── 商务座 ────────────────────────────────────────────
    -- 布局：A / C / F，每节车厢 8 排（24座）
    IF @total_business > 0
    BEGIN
        SET @remaining = @total_business;
        WHILE @remaining > 0
        BEGIN
            SET @rows_in_carriage = 8;
            SET @row = 1;
            WHILE @row <= @rows_in_carriage AND @remaining > 0
            BEGIN
                -- A 座
                IF @remaining > 0
                BEGIN
                    SET @seat_no = RIGHT('0' + CAST(@row AS NVARCHAR), 2) + 'A';
                    INSERT INTO Seats(train_id, carriage_no, seat_no, seat_type, window_side)
                    VALUES (@train_id, @carriage, @seat_no, 'business', 'A');
                    SET @remaining -= 1;
                END
                -- C 座
                IF @remaining > 0
                BEGIN
                    SET @seat_no = RIGHT('0' + CAST(@row AS NVARCHAR), 2) + 'C';
                    INSERT INTO Seats(train_id, carriage_no, seat_no, seat_type, window_side)
                    VALUES (@train_id, @carriage, @seat_no, 'business', 'C');
                    SET @remaining -= 1;
                END
                -- F 座
                IF @remaining > 0
                BEGIN
                    SET @seat_no = RIGHT('0' + CAST(@row AS NVARCHAR), 2) + 'F';
                    INSERT INTO Seats(train_id, carriage_no, seat_no, seat_type, window_side)
                    VALUES (@train_id, @carriage, @seat_no, 'business', 'F');
                    SET @remaining -= 1;
                END
                SET @row += 1;
            END
            SET @carriage += 1;
        END
    END

    -- ── 一等座 ────────────────────────────────────────────
    -- 布局：A / C | D / F（2+2），每节车厢 13 排（52座）
    IF @total_first > 0
    BEGIN
        SET @remaining = @total_first;
        WHILE @remaining > 0
        BEGIN
            SET @rows_in_carriage = 13;
            SET @row = 1;
            WHILE @row <= @rows_in_carriage AND @remaining > 0
            BEGIN
                -- A
                IF @remaining > 0
                BEGIN
                    SET @seat_no = RIGHT('0' + CAST(@row AS NVARCHAR), 2) + 'A';
                    INSERT INTO Seats(train_id, carriage_no, seat_no, seat_type, window_side)
                    VALUES (@train_id, @carriage, @seat_no, 'first', 'A');
                    SET @remaining -= 1;
                END
                -- C
                IF @remaining > 0
                BEGIN
                    SET @seat_no = RIGHT('0' + CAST(@row AS NVARCHAR), 2) + 'C';
                    INSERT INTO Seats(train_id, carriage_no, seat_no, seat_type, window_side)
                    VALUES (@train_id, @carriage, @seat_no, 'first', 'C');
                    SET @remaining -= 1;
                END
                -- D
                IF @remaining > 0
                BEGIN
                    SET @seat_no = RIGHT('0' + CAST(@row AS NVARCHAR), 2) + 'D';
                    INSERT INTO Seats(train_id, carriage_no, seat_no, seat_type, window_side)
                    VALUES (@train_id, @carriage, @seat_no, 'first', 'D');
                    SET @remaining -= 1;
                END
                -- F
                IF @remaining > 0
                BEGIN
                    SET @seat_no = RIGHT('0' + CAST(@row AS NVARCHAR), 2) + 'F';
                    INSERT INTO Seats(train_id, carriage_no, seat_no, seat_type, window_side)
                    VALUES (@train_id, @carriage, @seat_no, 'first', 'F');
                    SET @remaining -= 1;
                END
                SET @row += 1;
            END
            SET @carriage += 1;
        END
    END

    -- ── 二等座 ────────────────────────────────────────────
    -- 布局：A / B / C | D / F（3+2），每节车厢 17 排（85座）
    IF @total_second > 0
    BEGIN
        SET @remaining = @total_second;
        WHILE @remaining > 0
        BEGIN
            SET @rows_in_carriage = 17;
            SET @row = 1;
            WHILE @row <= @rows_in_carriage AND @remaining > 0
            BEGIN
                -- A
                IF @remaining > 0
                BEGIN
                    SET @seat_no = RIGHT('0' + CAST(@row AS NVARCHAR), 2) + 'A';
                    INSERT INTO Seats(train_id, carriage_no, seat_no, seat_type, window_side)
                    VALUES (@train_id, @carriage, @seat_no, 'second', 'A');
                    SET @remaining -= 1;
                END
                -- B
                IF @remaining > 0
                BEGIN
                    SET @seat_no = RIGHT('0' + CAST(@row AS NVARCHAR), 2) + 'B';
                    INSERT INTO Seats(train_id, carriage_no, seat_no, seat_type, window_side)
                    VALUES (@train_id, @carriage, @seat_no, 'second', 'B');
                    SET @remaining -= 1;
                END
                -- C
                IF @remaining > 0
                BEGIN
                    SET @seat_no = RIGHT('0' + CAST(@row AS NVARCHAR), 2) + 'C';
                    INSERT INTO Seats(train_id, carriage_no, seat_no, seat_type, window_side)
                    VALUES (@train_id, @carriage, @seat_no, 'second', 'C');
                    SET @remaining -= 1;
                END
                -- D
                IF @remaining > 0
                BEGIN
                    SET @seat_no = RIGHT('0' + CAST(@row AS NVARCHAR), 2) + 'D';
                    INSERT INTO Seats(train_id, carriage_no, seat_no, seat_type, window_side)
                    VALUES (@train_id, @carriage, @seat_no, 'second', 'D');
                    SET @remaining -= 1;
                END
                -- F
                IF @remaining > 0
                BEGIN
                    SET @seat_no = RIGHT('0' + CAST(@row AS NVARCHAR), 2) + 'F';
                    INSERT INTO Seats(train_id, carriage_no, seat_no, seat_type, window_side)
                    VALUES (@train_id, @carriage, @seat_no, 'second', 'F');
                    SET @remaining -= 1;
                END
                SET @row += 1;
            END
            SET @carriage += 1;
        END
    END

    PRINT CONCAT('列车 ID=', @train_id, ' 座位生成完成，共 ', @carriage - 1, ' 节车厢');
END
GO

-- =============================================
-- 为所有列车执行座位生成
-- =============================================
DECLARE @tid INT;
DECLARE cur CURSOR FOR
    SELECT id FROM Trains WHERE is_active = 1 ORDER BY id;

OPEN cur;
FETCH NEXT FROM cur INTO @tid;
WHILE @@FETCH_STATUS = 0
BEGIN
    EXEC sp_GenerateSeats @train_id = @tid;
    FETCH NEXT FROM cur INTO @tid;
END
CLOSE cur;
DEALLOCATE cur;
GO

-- 验证结果
SELECT
    t.train_number,
    t.train_type,
    s.seat_type,
    COUNT(*) AS seat_count,
    MIN(s.carriage_no) AS first_carriage,
    MAX(s.carriage_no) AS last_carriage
FROM Seats s
JOIN Trains t ON t.id = s.train_id
GROUP BY t.train_number, t.train_type, s.seat_type
ORDER BY t.train_number, s.seat_type;
GO

PRINT '所有列车座位数据生成完成！';
GO
