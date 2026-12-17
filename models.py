"""
Modèles SQLModel pour le projet SQL Murder Mystery.

Les 9 tables de la base SQLite sont représentées.
Les tables sans clé primaire explicite utilisent rowid.
"""

from sqlmodel import Field, Relationship, SQLModel


# ---------------------------------------------------------------------------
# 1/9 : CrimeSceneReport
# ---------------------------------------------------------------------------


class CrimeSceneReport(SQLModel, table=True):
    """Rapports de scènes de crime."""

    __tablename__ = "crime_scene_report"

    rowid: int | None = Field(default=None, primary_key=True)
    date: int
    type: str
    description: str
    city: str


# ---------------------------------------------------------------------------
# 2/9 : DriversLicense
# ---------------------------------------------------------------------------


class DriversLicense(SQLModel, table=True):
    """Informations sur les permis de conduire."""

    __tablename__ = "drivers_license"

    id: int | None = Field(default=None, primary_key=True)
    age: int
    height: int
    eye_color: str
    hair_color: str
    gender: str
    plate_number: str
    car_make: str
    car_model: str

    persons: list["Person"] = Relationship(back_populates="license")


# ---------------------------------------------------------------------------
# 3/9 : Income
# ---------------------------------------------------------------------------


class Income(SQLModel, table=True):
    """Informations sur les revenus."""

    __tablename__ = "income"

    ssn: str = Field(primary_key=True)
    annual_income: int

    persons: list["Person"] = Relationship(back_populates="income")


# ---------------------------------------------------------------------------
# 4/9 : Person
# ---------------------------------------------------------------------------


class Person(SQLModel, table=True):
    """Table centrale des personnes."""

    __tablename__ = "person"

    id: int | None = Field(default=None, primary_key=True)
    name: str

    license_id: int | None = Field(default=None, foreign_key="drivers_license.id")

    address_number: int
    address_street_name: str

    ssn: str | None = Field(default=None, foreign_key="income.ssn")

    # Relations optionnelles vers les tables de référence
    license: DriversLicense | None = Relationship(back_populates="persons")

    income: Income | None = Relationship(back_populates="persons")

    # Relations vers les tables d'enquête
    interviews: list["Interview"] = Relationship(back_populates="person")

    memberships: list["GetFitNowMember"] = Relationship(back_populates="person")

    facebook_checkins: list["FacebookEventCheckin"] = Relationship(
        back_populates="person"
    )


# ---------------------------------------------------------------------------
# 5/9 : GetFitNowMember
# ---------------------------------------------------------------------------


class GetFitNowMember(SQLModel, table=True):
    """Membres du club Get Fit Now."""

    __tablename__ = "get_fit_now_member"

    id: str = Field(primary_key=True)
    person_id: int = Field(foreign_key="person.id")
    name: str
    membership_start_date: int
    membership_status: str

    person: Person = Relationship(back_populates="memberships")

    check_ins: list["GetFitNowCheckIn"] = Relationship(back_populates="member")


# ---------------------------------------------------------------------------
# 6/9 : Interview
# ---------------------------------------------------------------------------


class Interview(SQLModel, table=True):
    """Transcriptions des interrogatoires."""

    __tablename__ = "interview"

    rowid: int | None = Field(default=None, primary_key=True)
    person_id: int = Field(foreign_key="person.id")
    transcript: str

    person: Person = Relationship(back_populates="interviews")


# ---------------------------------------------------------------------------
# 7/9 : GetFitNowCheckIn
# ---------------------------------------------------------------------------


class GetFitNowCheckIn(SQLModel, table=True):
    """Entrées et sorties du club de sport."""

    __tablename__ = "get_fit_now_check_in"

    rowid: int | None = Field(default=None, primary_key=True)

    membership_id: str = Field(foreign_key="get_fit_now_member.id")

    check_in_date: int
    check_in_time: int
    check_out_time: int

    member: GetFitNowMember = Relationship(back_populates="check_ins")


# ---------------------------------------------------------------------------
# 8/9 : FacebookEventCheckin
# ---------------------------------------------------------------------------


class FacebookEventCheckin(SQLModel, table=True):
    """Participations aux événements Facebook."""

    __tablename__ = "facebook_event_checkin"

    rowid: int | None = Field(default=None, primary_key=True)
    person_id: int = Field(foreign_key="person.id")
    event_id: int
    event_name: str
    date: int

    person: Person = Relationship(back_populates="facebook_checkins")


# ---------------------------------------------------------------------------
# 9/9 : Solution
# ---------------------------------------------------------------------------


class Solution(SQLModel, table=True):
    """Table de validation de la solution."""

    __tablename__ = "solution"

    rowid: int | None = Field(default=None, primary_key=True)
    user: int
    value: str
