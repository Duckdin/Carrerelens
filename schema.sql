-- JOB
/*Create the table for the JOB*/
CREATE TABLE IF NOT EXISTS JOB(
    id INTEGER,
    jobID VARCHAR(255),
    jobTitle VARCHAR(255),
    company VARCHAR(255),
    city VARCHAR(255),
    employmentTypes VARCHAR(100),
    applicationLink VARCHAR(2048),
    description TEXT,
    country CHAR(2),
    isRemote INTEGER,
    minSalary REAL,
    maxSalary REAL,
    salaryPeriod VARCHAR(50),
    postedAt VARCHAR(50),
    source VARCHAR(50) NOT NULL,
    collectedAt VARCHAR(50) NOT NULL,

    /* ID PK constraint */
    CONSTRAINT id_pk PRIMARY KEY (id),

    /* Composite unique constraint */
    CONSTRAINT source_jobID_unique UNIQUE (source, jobID),

    /*Ensure that isRemote can only contain 0, 1 or Null*/
    CONSTRAINT isRemote_check CHECK (isRemote IN (0, 1))
);
