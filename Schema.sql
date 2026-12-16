create table voters (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    email VARCHAR(50) NOT NULL UNIQUE,
    has_voted BOOLEAN NOT NULL DEFAULT FALSE,
);
create table candidates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    party VARCHAR(20),
    votes INT NOT NULL DEFAULT 0
);
create table votes(
    id INT AUTO_INCREMENT PRIMARY KEY,
    voter_id INT NOT NULL UNIQUE,
    candidate_id INT NOT NULL,
    CONSTRAINT fk_id_voters
        FOREIGN KEY (voter_id) REFERENCES voters(id),
    CONSTRAINT fk_id_candidates
        FOREIGN KEY (candidate_id) REFERENCES candidates(id)
);