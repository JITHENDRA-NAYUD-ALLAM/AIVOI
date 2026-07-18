-- HCP CRM Database Schema
-- MySQL 8.0+

CREATE DATABASE IF NOT EXISTS hcp_crm
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE hcp_crm;

CREATE TABLE IF NOT EXISTS hcps (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    specialty VARCHAR(255),
    institution VARCHAR(255),
    email VARCHAR(255),
    phone VARCHAR(50),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_hcp_name (name),
    INDEX idx_hcp_specialty (specialty)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS interactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    hcp_id INT,
    hcp_name VARCHAR(255) NOT NULL,
    interaction_type VARCHAR(100) DEFAULT 'Meeting',
    interaction_date DATETIME NOT NULL,
    attendees TEXT,
    topics_discussed TEXT,
    materials_shared TEXT,
    samples_distributed TEXT,
    sentiment VARCHAR(50) DEFAULT 'Neutral',
    outcomes TEXT,
    follow_up_actions TEXT,
    ai_suggested_followups TEXT,
    voice_note_summary TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_interaction_hcp_id (hcp_id),
    INDEX idx_interaction_hcp_name (hcp_name),
    INDEX idx_interaction_date (interaction_date),
    CONSTRAINT fk_interaction_hcp FOREIGN KEY (hcp_id) REFERENCES hcps(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Sample HCP data
INSERT INTO hcps (name, specialty, institution, email) VALUES
('Dr. Rajesh Sharma', 'Oncology', 'Apollo Hospital', 'r.sharma@apollo.com'),
('Dr. Priya Mehta', 'Cardiology', 'Fortis Healthcare', 'p.mehta@fortis.com'),
('Dr. Anil Kumar', 'Neurology', 'Max Super Speciality', 'a.kumar@max.com'),
('Dr. Sarah Johnson', 'Endocrinology', 'Medanta Hospital', 's.johnson@medanta.com'),
('Dr. Michael Chen', 'Pulmonology', 'AIIMS Delhi', 'm.chen@aiims.edu'),
('Dr. Emily Davis', 'Rheumatology', 'Columbia Asia', 'e.davis@columbia.com'),
('Dr. James Wilson', 'Gastroenterology', 'Manipal Hospital', 'j.wilson@manipal.com'),
('Dr. Lisa Anderson', 'Dermatology', 'Narayana Health', 'l.anderson@narayana.com');
