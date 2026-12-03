-- ============================================================
-- 抖音 AI 应用（LLM 应用设计实验）数据库脚本
-- 学号：24001011029  姓名：赵雨欣
-- 说明：本脚本可直接重建数据库、表结构与测试数据
-- 执行：mysql -u root -p < backend/sql/init.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS `douyin_llm`
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_general_ci;

USE `douyin_llm`;

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS `messages`;
DROP TABLE IF EXISTS `sessions`;
DROP TABLE IF EXISTS `comment_analyses`;

SET FOREIGN_KEY_CHECKS = 1;

-- ------------------------------------------------------------
-- 1. 会话表：一次连续对话
-- ------------------------------------------------------------
CREATE TABLE `sessions` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '会话ID',
  `title` VARCHAR(100) NOT NULL DEFAULT '新的对话' COMMENT '会话标题（取首条消息前16字）',
  `summary` TEXT NULL COMMENT '早期消息压缩后的摘要',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='会话表';

-- ------------------------------------------------------------
-- 2. 消息表：会话内每一轮消息
-- ------------------------------------------------------------
CREATE TABLE `messages` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `session_id` BIGINT UNSIGNED NOT NULL COMMENT '所属会话',
  `role` ENUM('system','user','assistant') NOT NULL COMMENT '消息角色',
  `content` MEDIUMTEXT NOT NULL COMMENT '消息正文',
  `tokens` INT NOT NULL DEFAULT 0 COMMENT '估算 Token 数',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_session` (`session_id`, `id`),
  CONSTRAINT `fk_messages_session` FOREIGN KEY (`session_id`)
    REFERENCES `sessions` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='消息表';

-- ------------------------------------------------------------
-- 3. 评论分析表：Harness Engineering 结构化输出留档
-- ------------------------------------------------------------
CREATE TABLE `comment_analyses` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `raw_text` VARCHAR(1000) NOT NULL COMMENT '原始评论',
  `sentiment` ENUM('positive','neutral','negative') NOT NULL COMMENT '情感极性',
  `confidence` DECIMAL(4,3) NOT NULL COMMENT '置信度 0~1',
  `aspects` JSON NOT NULL COMMENT '评价维度数组',
  `entities` JSON NOT NULL COMMENT '实体数组 [{name,type}]',
  `summary` VARCHAR(255) NOT NULL COMMENT '一句话摘要',
  `need_review` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否需要人工复核',
  `model` VARCHAR(80) NOT NULL DEFAULT '' COMMENT '使用的模型',
  `latency_ms` INT NOT NULL DEFAULT 0 COMMENT '本次调用耗时',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='评论结构化分析表';

-- ------------------------------------------------------------
-- 4. 测试数据（会话 3 条、消息 10 条、分析记录 8 条）
-- ------------------------------------------------------------
INSERT INTO `sessions` (`id`, `title`, `summary`, `created_at`, `updated_at`) VALUES
(1, '大连秋天海边日落标题', NULL, '2026-12-01 09:12:00', '2026-12-01 09:15:00'),
(2, '探店口播脚本', '用户目标：30 秒探店口播；受众：同城大学生；风格：口语化、带节奏。', '2026-12-01 14:20:00', '2026-12-01 14:28:00'),
(3, '评论区舆情归纳', NULL, '2026-12-02 10:05:00', '2026-12-02 10:09:00');

INSERT INTO `messages` (`session_id`, `role`, `content`, `tokens`, `created_at`) VALUES
(1, 'user', '帮我给一条「大连秋天海边日落」的短视频起 3 条爆款标题。', 30, '2026-12-01 09:12:00'),
(1, 'assistant', '## 3 条备选标题\n1. 大连秋天的海，落日是免费滤镜（推荐：场景具体，「免费滤镜」有反差）\n2. 本地人才知道的日落机位，人少出片（推荐：制造信息差）\n3. 秋天的海风有点凉，落日很烫（推荐：情绪化表达，适合慢镜头）', 96, '2026-12-01 09:12:40'),
(1, 'user', '第 2 条再短一点，最好 12 个字以内。', 18, '2026-12-01 09:14:00'),
(1, 'assistant', '## 缩短版\n1. 本地人私藏日落机位（推荐：9 字，信息差最强）\n2. 大连日落，人少才出片（推荐：10 字，带指令感）', 60, '2026-12-01 09:14:30'),
(2, 'user', '写一条 30 秒的探店短视频口播脚本，店是学校门口新开的麻辣烫。', 33, '2026-12-01 14:20:00'),
(2, 'assistant', '【钩子】0-3 秒：镜头怼向冒热气的锅，「校门口这家麻辣烫，我连吃三天」\n【正文】4-20 秒：先给菜品特写，再拍自选称重过程，口播说价格\n【结尾】21-30 秒：「位置在评论区，饭点记得提前十分钟来」', 88, '2026-12-01 14:21:10'),
(2, 'user', '结尾改得更像学生说话的语气。', 15, '2026-12-01 14:27:00'),
(2, 'assistant', '【结尾】21-30 秒：「地址我扔评论区了，饭点人多，咱能早去就早去啊」', 40, '2026-12-01 14:27:30'),
(3, 'user', '我的视频评论区有人说「包装压烂了，客服还不回复」，帮我归纳问题并给改进建议。', 40, '2026-12-02 10:05:00'),
(3, 'assistant', '## 差评维度\n1. 包装：外包装受压变形\n2. 客服：已读不回，响应慢\n## 改进建议\n- 增加气泡柱或加厚纸箱\n- 设置 2 小时首响机制', 72, '2026-12-02 10:06:10');

INSERT INTO `comment_analyses`
(`raw_text`, `sentiment`, `confidence`, `aspects`, `entities`, `summary`, `need_review`, `model`, `latency_ms`, `created_at`) VALUES
('物流太慢了，等了六天才到，不过衣服质量是真的好，版型也显瘦。', 'neutral', 0.720, '["物流","质量","版型"]', '[]', '物流慢但衣服质量与版型满意', 0, 'deepseek-ai/DeepSeek-V4-Flash', 1840, '2026-12-01 09:30:00'),
('笑死，这就是你们说的次日达？包装都压烂了，客服还一直已读不回。', 'negative', 0.880, '["物流","包装","客服"]', '[]', '物流与包装差，客服不回复', 0, 'deepseek-ai/DeepSeek-V4-Flash', 2110, '2026-12-01 09:31:00'),
('姐妹们这个粉底真的可以，上脸通透不假白，已经回购第二瓶了。', 'positive', 0.910, '["妆效","质量"]', '[{"name":"粉底","type":"product"}]', '粉底妆效自然，已回购', 0, 'deepseek-ai/DeepSeek-V4-Flash', 1760, '2026-12-01 09:32:00'),
('直播间说的赠品呢？收到货只有主体，客服说活动结束了，有点失望。', 'negative', 0.840, '["客服","活动","包装"]', '[{"name":"直播间","type":"place"}]', '赠品未发，活动解释令人失望', 0, 'deepseek-ai/DeepSeek-V4-Flash', 1980, '2026-12-01 09:33:00'),
('这家店在大连高新园区，味道一般，但环境干净，适合带家里人。', 'neutral', 0.660, '["口味","环境"]', '[{"name":"大连高新园区","type":"place"}]', '口味一般但环境干净适合家庭', 0, 'deepseek-ai/DeepSeek-V4-Flash', 2050, '2026-12-01 15:10:00'),
('呵呵，真好，买完第二天就降价三十，客服说不能补差价。', 'negative', 0.520, '["价格","客服"]', '[]', '怀疑反讽：降价不补差价', 1, 'deepseek-ai/DeepSeek-V4-Flash', 2240, '2026-12-01 15:12:00'),
('画面太治愈了，海边日落这段我来回看了五遍。', 'positive', 0.930, '["画质","内容"]', '[]', '画面治愈，重复观看', 0, 'deepseek-ai/DeepSeek-V4-Flash', 1680, '2026-12-02 10:20:00'),
('求同款链接！！已经蹲了两天直播了，今天终于抢到。', 'positive', 0.860, '["直播","商品"]', '[{"name":"直播间","type":"place"}]', '蹲直播两天成功抢到商品', 0, 'deepseek-ai/DeepSeek-V4-Flash', 1710, '2026-12-02 10:22:00');
