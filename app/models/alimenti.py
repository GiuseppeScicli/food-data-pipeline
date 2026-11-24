from sqlalchemy import (
    JSON,
    REAL,
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship

from app.core.database import Base


class Angrafica_alimenti(Base):
    __tablename__ = "anagrafica_alimenti"

    codice_alimento = Column(String(6), primary_key=True)

    nome_alimento = Column(String, nullable=False)
    nome_scientifico = Column(String, nullable=True)
    nome_inglese = Column(String, nullable=True)
    Informazioni = Column(String, nullable=True)
    categoria = Column(String, nullable=False)
    parte_edibile = Column(Float, nullable=True)
    numero_campioni = Column(Integer, nullable=True)

    corponutriente = relationship(
        "Corponutriente",
        back_populates="alimento",
        uselist=False,
        cascade="all, delete-orphan",
    )
    corpominerale = relationship(
        "Corpominerale",
        back_populates="alimento",
        uselist=False,
        cascade="all, delete-orphan",
    )
    corpovitamine = relationship(
        "Corpovitamine", back_populates="alimento", uselist=False,
        cascade="all, delete-orphan",
    )
    corpoaminoacidi = relationship(
        "Corpoaminoacidi", back_populates="alimento", uselist=False,
        cascade="all, delete-orphan",
    )
    corpograssi = relationship(
        "Corpograssi", back_populates="alimento", uselist=False,
        cascade="all, delete-orphan",
    )
    corpozuccheri = relationship(
        "Corpozuccheri", back_populates="alimento", uselist=False,
        cascade="all, delete-orphan",
    )
    corpoaltri = relationship(
        "Corpoaltri", back_populates="alimento", uselist=False,
        cascade="all, delete-orphan",
    )
    cottura = relationship(
        "CotturaAlimento",
        back_populates="alimento",
        foreign_keys="CotturaAlimento.codice_alimento",
        uselist=False,
        cascade="all, delete-orphan",
    )
    chiave = relationship(
        "ChiaveAlimento",
        back_populates="alimento",
        uselist=False,
        cascade="all, delete-orphan",
    )


class Corponutriente(Base):
    __tablename__ = "corponutriente"

    id = Column(Integer, primary_key=True)
    codice_alimento = Column(
        String(6),
        ForeignKey("anagrafica_alimenti.codice_alimento"),
        nullable=False,
        unique=True,
    )
    quantita_riferimento = Column(Float, default=100.0, nullable=False)
    quantita_porzione_standard = Column(Float, nullable=True)
    unita_porzione_standard = Column(String(10), nullable=True)
    unita_riferimento = Column(String(10), default="g", nullable=False)

    alimento = relationship("Angrafica_alimenti", back_populates="corponutriente")
    valori = relationship(
        "Valore_macronutriente",
        back_populates="corponutriente",
        cascade="all, delete-orphan",
    )


class Macronutriente(Base):
    __tablename__ = "macronutriente"

    id = Column(Integer, primary_key=True)
    nome_macronutriente = Column(String, nullable=False, unique=True)
    unita_di_misura =  Column(String, nullable=False)

    valori = relationship("Valore_macronutriente", back_populates="macronutriente")


class Valore_macronutriente(Base):
    __tablename__ = "valore_macronutriente"
    __table_args__ = (
        UniqueConstraint(
            "id_corponutriente",
            "id_macronutriente",
            "id_tecnica",
            name="uq_corponutriente_macronutriente_tecnica",
        ),
    )

    id = Column(Integer, primary_key=True)
    id_corponutriente = Column(
        Integer, ForeignKey("corponutriente.id"), nullable=False
    )
    id_macronutriente = Column(
        Integer, ForeignKey("macronutriente.id"), nullable=False
    )
    id_tecnica = Column(Integer, ForeignKey("tecnica.id"), nullable=False)
    valore = Column(Float, nullable=True)
    valore_testuale = Column(String, nullable=True)
    min = Column(Float, nullable=True)
    max = Column(Float, nullable=True)
    valore_porzione = Column(Float, nullable=True)
    valore_porzione_testuale = Column(String, nullable=True)
    origine_dato = Column(String, nullable=True)
    referenze = Column(String, nullable=True)

    corponutriente = relationship("Corponutriente", back_populates="valori")
    macronutriente = relationship("Macronutriente", back_populates="valori")
    tecnica = relationship("Tecnica", back_populates="valori_macronutrienti")


class Corpominerale(Base):
    __tablename__ = "corpominerale"

    id = Column(Integer, primary_key=True)
    codice_alimento = Column(
        String(6),
        ForeignKey("anagrafica_alimenti.codice_alimento"),
        nullable=False,
        unique=True,
    )
    quantita_riferimento = Column(Float, default=100.0, nullable=False)
    quantita_porzione_standard = Column(Float, nullable=True)
    unita_porzione_standard = Column(String(10), nullable=True)
    unita_riferimento = Column(String(10), default="g", nullable=False)

    alimento = relationship("Angrafica_alimenti", back_populates="corpominerale")
    valori = relationship(
        "Valore_minerale",
        back_populates="corpominerale",
        cascade="all, delete-orphan",
    )


class Minerale(Base):
    __tablename__ = "minerale"

    id = Column(Integer, primary_key=True)
    nome_minerale = Column(String, nullable=False, unique=True)
    unita_di_misura =  Column(String, nullable=False)

    valori = relationship("Valore_minerale", back_populates="minerale")


class Valore_minerale(Base):
    __tablename__ = "valore_minerale"
    __table_args__ = (
        UniqueConstraint(
            "id_corpominerale",
            "id_minerale",
            "id_tecnica",
            name="uq_corpominerale_minerale_tecnica",
        ),
    )

    id = Column(Integer, primary_key=True)
    id_corpominerale = Column(Integer, ForeignKey("corpominerale.id"), nullable=False)
    id_minerale = Column(Integer, ForeignKey("minerale.id"), nullable=False)
    id_tecnica = Column(Integer, ForeignKey("tecnica.id"), nullable=False)
    valore = Column(Float, nullable=True)
    valore_testuale = Column(String, nullable=True)
    min = Column(Float, nullable=True)
    max = Column(Float, nullable=True)
    valore_porzione = Column(Float, nullable=True)
    valore_porzione_testuale = Column(String, nullable=True)
    origine_dato = Column(String, nullable=True)
    referenze = Column(String, nullable=True)

    corpominerale = relationship("Corpominerale", back_populates="valori")
    minerale = relationship("Minerale", back_populates="valori")
    tecnica = relationship("Tecnica", back_populates="valori_minerali")


class Corpovitamine(Base):
    __tablename__ = "corpovitamine"

    id = Column(Integer, primary_key=True)
    codice_alimento = Column(
        String(6), ForeignKey("anagrafica_alimenti.codice_alimento"),
        nullable=False, unique=True,
    )
    quantita_riferimento = Column(Float, default=100.0, nullable=False)
    quantita_porzione_standard = Column(Float, nullable=True)
    unita_porzione_standard = Column(String(10), nullable=True)
    unita_riferimento = Column(String(10), default="g", nullable=False)

    alimento = relationship("Angrafica_alimenti", back_populates="corpovitamine")
    valori = relationship(
        "Valore_vitamina", back_populates="corpovitamine",
        cascade="all, delete-orphan",
    )


class Vitamina(Base):
    __tablename__ = "vitamina"

    id = Column(Integer, primary_key=True)
    nome_vitamina = Column(String, nullable=False, unique=True)
    unita_di_misura =  Column(String, nullable=False)

    valori = relationship("Valore_vitamina", back_populates="vitamina")


class Valore_vitamina(Base):
    __tablename__ = "valore_vitamina"
    __table_args__ = (
        UniqueConstraint(
            "id_corpovitamine",
            "id_vitamina",
            "id_tecnica",
            name="uq_corpovitamine_vitamina_tecnica",
        ),
    )

    id = Column(Integer, primary_key=True)
    id_corpovitamine = Column(Integer, ForeignKey("corpovitamine.id"), nullable=False)
    id_vitamina = Column(Integer, ForeignKey("vitamina.id"), nullable=False)
    id_tecnica = Column(Integer, ForeignKey("tecnica.id"), nullable=False)
    valore = Column(Float, nullable=True)
    valore_testuale = Column(String, nullable=True)
    min = Column(Float, nullable=True)
    max = Column(Float, nullable=True)
    valore_porzione = Column(Float, nullable=True)
    valore_porzione_testuale = Column(String, nullable=True)
    origine_dato = Column(String, nullable=True)
    referenze = Column(String, nullable=True)

    corpovitamine = relationship("Corpovitamine", back_populates="valori")
    vitamina = relationship("Vitamina", back_populates="valori")
    tecnica = relationship("Tecnica", back_populates="valori_vitamine")


class Corpoaminoacidi(Base):
    __tablename__ = "corpoaminoacidi"

    id = Column(Integer, primary_key=True)
    codice_alimento = Column(
        String(6), ForeignKey("anagrafica_alimenti.codice_alimento"),
        nullable=False, unique=True,
    )
    quantita_riferimento = Column(Float, default=100.0, nullable=False)
    quantita_porzione_standard = Column(Float, nullable=True)
    unita_porzione_standard = Column(String(10), nullable=True)
    unita_riferimento = Column(String(10), default="g", nullable=False)

    alimento = relationship("Angrafica_alimenti", back_populates="corpoaminoacidi")
    valori = relationship(
        "Valore_aminoacido", back_populates="corpoaminoacidi",
        cascade="all, delete-orphan",
    )


class Aminoacido(Base):
    __tablename__ = "aminoacido"

    id = Column(Integer, primary_key=True)
    nome_aminoacido = Column(String, nullable=False, unique=True)
    unita_di_misura =  Column(String, nullable=False)

    valori = relationship("Valore_aminoacido", back_populates="aminoacido")


class Valore_aminoacido(Base):
    __tablename__ = "valore_aminoacido"
    __table_args__ = (
        UniqueConstraint(
            "id_corpoaminoacidi",
            "id_aminoacido",
            "id_tecnica",
            name="uq_corpoaminoacidi_aminoacido_tecnica",
        ),
    )

    id = Column(Integer, primary_key=True)
    id_corpoaminoacidi = Column(
        Integer, ForeignKey("corpoaminoacidi.id"), nullable=False
    )
    id_aminoacido = Column(Integer, ForeignKey("aminoacido.id"), nullable=False)
    id_tecnica = Column(Integer, ForeignKey("tecnica.id"), nullable=False)
    valore = Column(Float, nullable=True)
    valore_testuale = Column(String, nullable=True)
    min = Column(Float, nullable=True)
    max = Column(Float, nullable=True)
    valore_porzione = Column(Float, nullable=True)
    valore_porzione_testuale = Column(String, nullable=True)
    origine_dato = Column(String, nullable=True)
    referenze = Column(String, nullable=True)

    corpoaminoacidi = relationship("Corpoaminoacidi", back_populates="valori")
    aminoacido = relationship("Aminoacido", back_populates="valori")
    tecnica = relationship("Tecnica", back_populates="valori_aminoacidi")


class Corpograssi(Base):
    __tablename__ = "corpograssi"

    id = Column(Integer, primary_key=True)
    codice_alimento = Column(
        String(6), ForeignKey("anagrafica_alimenti.codice_alimento"),
        nullable=False, unique=True,
    )
    quantita_riferimento = Column(Float, default=100.0, nullable=False)
    quantita_porzione_standard = Column(Float, nullable=True)
    unita_porzione_standard = Column(String(10), nullable=True)
    unita_riferimento = Column(String(10), default="g", nullable=False)

    alimento = relationship("Angrafica_alimenti", back_populates="corpograssi")
    valori = relationship(
        "Valore_grasso", back_populates="corpograssi",
        cascade="all, delete-orphan",
    )


class Grasso(Base):
    __tablename__ = "grasso"

    id = Column(Integer, primary_key=True)
    nome_grasso = Column(String, nullable=False, unique=True)
    unita_di_misura =  Column(String, nullable=False)

    valori = relationship("Valore_grasso", back_populates="grasso")


class Valore_grasso(Base):
    __tablename__ = "valore_grasso"
    __table_args__ = (
        UniqueConstraint(
            "id_corpograssi",
            "id_grasso",
            "id_tecnica",
            name="uq_corpograssi_grasso_tecnica",
        ),
    )

    id = Column(Integer, primary_key=True)
    id_corpograssi = Column(Integer, ForeignKey("corpograssi.id"), nullable=False)
    id_grasso = Column(Integer, ForeignKey("grasso.id"), nullable=False)
    id_tecnica = Column(Integer, ForeignKey("tecnica.id"), nullable=False)
    valore = Column(Float, nullable=True)
    valore_testuale = Column(String, nullable=True)
    min = Column(Float, nullable=True)
    max = Column(Float, nullable=True)
    valore_porzione = Column(Float, nullable=True)
    valore_porzione_testuale = Column(String, nullable=True)
    origine_dato = Column(String, nullable=True)
    referenze = Column(String, nullable=True)

    corpograssi = relationship("Corpograssi", back_populates="valori")
    grasso = relationship("Grasso", back_populates="valori")
    tecnica = relationship("Tecnica", back_populates="valori_grassi")


class Corpozuccheri(Base):
    __tablename__ = "corpozuccheri"

    id = Column(Integer, primary_key=True)
    codice_alimento = Column(
        String(6), ForeignKey("anagrafica_alimenti.codice_alimento"),
        nullable=False, unique=True,
    )
    quantita_riferimento = Column(Float, default=100.0, nullable=False)
    quantita_porzione_standard = Column(Float, nullable=True)
    unita_porzione_standard = Column(String(10), nullable=True)
    unita_riferimento = Column(String(10), default="g", nullable=False)

    alimento = relationship("Angrafica_alimenti", back_populates="corpozuccheri")
    valori = relationship(
        "Valore_zucchero", back_populates="corpozuccheri",
        cascade="all, delete-orphan",
    )


class Zucchero(Base):
    __tablename__ = "zucchero"

    id = Column(Integer, primary_key=True)
    nome_zucchero = Column(String, nullable=False, unique=True)
    unita_di_misura =  Column(String, nullable=False)

    valori = relationship("Valore_zucchero", back_populates="zucchero")


class Valore_zucchero(Base):
    __tablename__ = "valore_zucchero"
    __table_args__ = (
        UniqueConstraint(
            "id_corpozuccheri",
            "id_zucchero",
            "id_tecnica",
            name="uq_corpozuccheri_zucchero_tecnica",
        ),
    )

    id = Column(Integer, primary_key=True)
    id_corpozuccheri = Column(Integer, ForeignKey("corpozuccheri.id"), nullable=False)
    id_zucchero = Column(Integer, ForeignKey("zucchero.id"), nullable=False)
    id_tecnica = Column(Integer, ForeignKey("tecnica.id"), nullable=False)
    valore = Column(Float, nullable=True)
    valore_testuale = Column(String, nullable=True)
    min = Column(Float, nullable=True)
    max = Column(Float, nullable=True)
    valore_porzione = Column(Float, nullable=True)
    valore_porzione_testuale = Column(String, nullable=True)
    origine_dato = Column(String, nullable=True)
    referenze = Column(String, nullable=True)

    corpozuccheri = relationship("Corpozuccheri", back_populates="valori")
    zucchero = relationship("Zucchero", back_populates="valori")
    tecnica = relationship("Tecnica", back_populates="valori_zuccheri")


class Corpoaltri(Base):
    __tablename__ = "corpoaltri"

    id = Column(Integer, primary_key=True)
    codice_alimento = Column(
        String(6), ForeignKey("anagrafica_alimenti.codice_alimento"),
        nullable=False, unique=True,
    )
    quantita_riferimento = Column(Float, default=100.0, nullable=False)
    quantita_porzione_standard = Column(Float, nullable=True)
    unita_porzione_standard = Column(String(10), nullable=True)
    unita_riferimento = Column(String(10), default="g", nullable=False)

    alimento = relationship("Angrafica_alimenti", back_populates="corpoaltri")
    valori = relationship(
        "Valore_altro", back_populates="corpoaltri",
        cascade="all, delete-orphan",
    )


class Altro(Base):
    __tablename__ = "altro"

    id = Column(Integer, primary_key=True)
    nome_altro = Column(String, nullable=False, unique=True)
    unita_di_misura =  Column(String, nullable=False)

    valori = relationship("Valore_altro", back_populates="altro")


class Valore_altro(Base):
    __tablename__ = "valore_altro"
    __table_args__ = (
        UniqueConstraint(
            "id_corpoaltri",
            "id_altro",
            "id_tecnica",
            name="uq_corpoaltri_altro_tecnica",
        ),
    )

    id = Column(Integer, primary_key=True)
    id_corpoaltri = Column(Integer, ForeignKey("corpoaltri.id"), nullable=False)
    id_altro = Column(Integer, ForeignKey("altro.id"), nullable=False)
    id_tecnica = Column(Integer, ForeignKey("tecnica.id"), nullable=False)
    valore = Column(Float, nullable=True)
    valore_testuale = Column(String, nullable=True)
    min = Column(Float, nullable=True)
    max = Column(Float, nullable=True)
    valore_porzione = Column(Float, nullable=True)
    valore_porzione_testuale = Column(String, nullable=True)
    origine_dato = Column(String, nullable=True)
    referenze = Column(String, nullable=True)

    corpoaltri = relationship("Corpoaltri", back_populates="valori")
    altro = relationship("Altro", back_populates="valori")
    tecnica = relationship("Tecnica", back_populates="valori_altri")


class Tecnica(Base):
    __tablename__ = "tecnica"

    id = Column(Integer, primary_key=True)
    tipo_tecnica = Column(String, nullable=False, unique=True)

    valori_macronutrienti = relationship(
        "Valore_macronutriente", back_populates="tecnica"
    )
    valori_minerali = relationship("Valore_minerale", back_populates="tecnica")
    valori_vitamine = relationship("Valore_vitamina", back_populates="tecnica")
    valori_aminoacidi = relationship("Valore_aminoacido", back_populates="tecnica")
    valori_grassi = relationship("Valore_grasso", back_populates="tecnica")
    valori_zuccheri = relationship("Valore_zucchero", back_populates="tecnica")
    valori_altri = relationship("Valore_altro", back_populates="tecnica")


class CotturaAlimento(Base):
    """Stato di cottura di un alimento e, se cotto, l'alimento crudo di riferimento.

    Una riga per ogni alimento dell'anagrafica. Più alimenti cotti possono
    riferirsi allo stesso crudo. Che il crudo di riferimento non sia a sua
    volta cotto è verificato dall'importazione e dai controlli, non da un
    vincolo del database.
    """

    __tablename__ = "cottura_alimento"
    __table_args__ = (
        CheckConstraint(
            "(stato_cottura AND codice_alimento_crudo IS NOT NULL) "
            "OR (NOT stato_cottura AND codice_alimento_crudo IS NULL)",
            name="ck_cottura_alimento_crudo_coerente",
        ),
        CheckConstraint(
            "codice_alimento_crudo <> codice_alimento",
            name="ck_cottura_alimento_crudo_diverso",
        ),
    )

    codice_alimento = Column(
        String(6),
        ForeignKey(
            "anagrafica_alimenti.codice_alimento",
            name="fk_cottura_alimento_codice_alimento",
        ),
        primary_key=True,
    )
    stato_cottura = Column(Boolean, nullable=False)
    codice_alimento_crudo = Column(
        String(6),
        ForeignKey(
            "anagrafica_alimenti.codice_alimento",
            name="fk_cottura_alimento_codice_alimento_crudo",
        ),
        nullable=True,
        index=True,
    )

    alimento = relationship(
        "Angrafica_alimenti",
        back_populates="cottura",
        foreign_keys=[codice_alimento],
    )
    alimento_crudo = relationship(
        "Angrafica_alimenti",
        foreign_keys=[codice_alimento_crudo],
    )


class Chiave(Base):
    """Chiave di raggruppamento degli alimenti, assegnata a mano.

    Il nome è unico, non vuoto e senza spazi ai bordi. L'id è interno: l'Excel
    e l'importatore identificano le chiavi per nome. La descrizione è
    facoltativa (una per chiave).
    """

    __tablename__ = "chiave"
    __table_args__ = (
        CheckConstraint(
            "nome <> '' AND nome = TRIM(nome)",
            name="ck_chiave_nome_valido",
        ),
        UniqueConstraint("nome", name="uq_chiave_nome"),
    )

    id = Column(Integer, primary_key=True)
    nome = Column(String, nullable=False)
    descrizione = Column(String, nullable=True)

    # passive_deletes="all": eliminare una chiave ancora usata deve fallire per
    # la chiave esterna, non svuotare id_chiave degli alimenti collegati.
    alimenti = relationship("ChiaveAlimento", back_populates="chiave", passive_deletes="all")
    # Gli embedding sono dati derivati: li elimina il database (ON DELETE CASCADE).
    embeddings = relationship(
        "EmbeddingChiave",
        back_populates="chiave",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class ChiaveAlimento(Base):
    """Chiave assegnata a un alimento: una sola per codice, condivisibile.

    Che ogni alimento dell'anagrafica abbia la sua riga è garantito
    dall'importazione e dai controlli, non da un vincolo del database.
    """

    __tablename__ = "chiave_alimento"

    codice_alimento = Column(
        String(6),
        ForeignKey(
            "anagrafica_alimenti.codice_alimento",
            name="fk_chiave_alimento_codice_alimento",
        ),
        primary_key=True,
    )
    id_chiave = Column(
        Integer,
        ForeignKey("chiave.id", name="fk_chiave_alimento_id_chiave"),
        nullable=False,
        index=True,
    )

    alimento = relationship("Angrafica_alimenti", back_populates="chiave")
    chiave = relationship("Chiave", back_populates="alimenti")


# real[] su PostgreSQL; JSON su SQLite, usato solo dai test, che non ha array.
TIPO_VETTORE = ARRAY(REAL()).with_variant(JSON(none_as_null=True), "sqlite")


class EmbeddingChiave(Base):
    """Embedding di una chiave (nome + descrizione del sapore) calcolato da un modello.

    Una riga per chiave e modello. ``testo_embedding`` e ``impronta`` permettono
    di riconoscere un embedding non più allineato a nome e descrizione attuali.
    I vincoli sull'array (una dimensione, lunghezza = ``dimensione``, nessun
    NULL) esistono solo su PostgreSQL.
    """

    __tablename__ = "embedding_chiave"
    __table_args__ = (
        CheckConstraint("dimensione > 0", name="ck_embedding_chiave_dimensione_positiva"),
        CheckConstraint(
            "modello <> '' AND digest_modello <> '' AND testo_embedding <> ''",
            name="ck_embedding_chiave_testi_non_vuoti",
        ),
        CheckConstraint("length(impronta) = 64", name="ck_embedding_chiave_impronta"),
        CheckConstraint(
            "array_ndims(embedding) = 1 AND cardinality(embedding) = dimensione "
            "AND array_position(embedding, NULL) IS NULL",
            name="ck_embedding_chiave_vettore",
        ).ddl_if(dialect="postgresql"),
    )

    id_chiave = Column(
        Integer,
        ForeignKey("chiave.id", name="fk_embedding_chiave_id_chiave", ondelete="CASCADE"),
        primary_key=True,
    )
    modello = Column(String, primary_key=True)
    digest_modello = Column(String, nullable=False)
    dimensione = Column(Integer, nullable=False)
    testo_embedding = Column(String, nullable=False)
    impronta = Column(String(64), nullable=False)
    embedding = Column(TIPO_VETTORE, nullable=False)
    creato_il = Column(DateTime(timezone=True), nullable=False)

    chiave = relationship("Chiave", back_populates="embeddings")
