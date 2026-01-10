CREATE DATABASE cas_cliniques;
\c cas_cliniques 
-- Table patients
CREATE TABLE patients (
    id SERIAL PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    prenom VARCHAR(100) NOT NULL,
    date_naissance DATE,
    sexe VARCHAR(10),
    antecedents TEXT
);

-- Table cas_cliniques
CREATE TABLE cas_cliniques (
    id SERIAL PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(id),
    titre VARCHAR(255) NOT NULL,
    contexte TEXT,
    date_consultation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    diagnostic TEXT,
    traitement TEXT,
    examens TEXT,
    suivi TEXT,
    medecin_responsable VARCHAR(100)
);

ALTER TABLE cas_cliniques ADD COLUMN embedding vector(1536);

ALTER TABLE cas_cliniques
ADD COLUMN ts tsvector GENERATED ALWAYS AS (
    to_tsvector('french', coalesce(titre,'') || ' ' || coalesce(contexte,'') || ' ' ||
                 coalesce(diagnostic,'') || ' ' || coalesce(traitement,''))
) STORED;

CREATE INDEX idx_ts_cas ON cas_cliniques USING GIN (ts);

-- Table symptomes
CREATE TABLE symptomes (
    id SERIAL PRIMARY KEY,
    cas_id INTEGER REFERENCES cas_cliniques(id),
    description VARCHAR(255) NOT NULL
);

-- Table examens
CREATE TABLE examens (
    id SERIAL PRIMARY KEY,
    cas_id INTEGER REFERENCES cas_cliniques(id),
    type VARCHAR(100) NOT NULL,
    resultat TEXT
);

-- Table diagnostics (optionnelle)
CREATE TABLE diagnostics (
    id SERIAL PRIMARY KEY,
    cas_id INTEGER REFERENCES cas_cliniques(id),
    description TEXT NOT NULL
);

-- Ajouter un patient
INSERT INTO patients (nom, prenom, date_naissance, sexe, antecedents)
VALUES ('STALON', 'mireille', '1985-05-15', 'Femme', 'Hypertension, Diabète de type 2');

-- Ajouter un cas clinique
INSERT INTO cas_cliniques (patient_id, titre, contexte, diagnostic, traitement, suivi, medecin_responsable)
VALUES (
    1,
    'Fièvre persistante chez une patiente diabétique',
    'Patiente de 38 ans, fièvre depuis 5 jours, antécédents d''hypertension et diabète. Pas d''amélioration sous antipyrétiques.',
    'Infection virale non spécifiée, suspicion de dengue (sérologie en cours)',
    'Repos strict, hydratation IV, paracétamol 1g x3/jour, surveillance hépatique et rénale.',
    'Amélioration des symptômes après 48h. Sortie à J5 avec recommandations de suivi en ville.',
    'Dr. Nguembou Line'
);

-- Ajouter des symptômes pour ce cas
INSERT INTO symptomes (cas_id, description)
VALUES
    (1, 'Fièvre > 39°C'),
    (1, 'Céphalées intenses'),
    (1, 'Fatigue généralisée'),
    (1, 'Nausées');

-- Ajouter des examens pour ce cas
INSERT INTO examens (cas_id, type, resultat)
VALUES
    (1, 'Biologie', 'CRP: 120 mg/L, Hémoglobine: 13.2 g/dL, Glycémie: 1.8 g/L'),
    (1, 'Imagerie', 'Radiographie thoracique: normale, Échographie abdominale: foie homogène');

-- Ajouter un diagnostic (optionnel)
INSERT INTO diagnostics (cas_id, description)
VALUES (
    1,
    'Infection virale non spécifiée, suspicion de dengue (à confirmer par sérologie).'
);
-- Sélectionnez les colonnes nécessaires et joignez les tables pour créer un "document" brut

-- Sélectionnez les colonnes nécessaires et joignez les tables pour créer un "document" brut
SELECT
    cc.id AS cas_id,
    cc.titre,
    cc.contexte,
    cc.diagnostic,
    STRING_AGG(s.description, ' ; ') AS symptomes_liste,
    STRING_AGG(e.type || ': ' || e.resultat, ' ; ') AS examens_liste
FROM 
    cas_cliniques cc
LEFT JOIN symptomes s ON cc.id = s.cas_id
LEFT JOIN examens e ON cc.id = e.cas_id
GROUP BY 
    cc.id, cc.titre, cc.contexte, cc.diagnostics
ORDER BY 
    cc.id;

CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS document_chunks (
    id SERIAL PRIMARY KEY,
    content TEXT,
    embedding vector(1536)  -- Dimension typique pour DeepSeek (ajuste si nécessaire)
);
CREATE INDEX ON document_chunks USING ivfflat (embedding) WITH (lists = 100);
