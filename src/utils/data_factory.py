"""Test data factories producing isolated, collision-free payloads."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import uuid


@dataclass(frozen=True)
class UserPayload:
    """User account registration payload matching /api/createAccount fields."""

    name: str
    email: str
    password: str
    title: str
    birth_date: str
    birth_month: str
    birth_year: str
    firstname: str
    lastname: str
    company: str
    address1: str
    address2: str
    country: str
    zipcode: str
    state: str
    city: str
    mobile_number: str

    def to_form_data(self) -> dict[str, str]:
        """Return form-encoded dictionary expected by the AutomationExercise API."""
        return asdict(self)


def build_unique_user(prefix: str = "qa_user") -> UserPayload:
    """Generate a unique user account payload for isolated test execution."""
    token = uuid.uuid4().hex[:10]
    first_name = "Test"
    last_name = f"User{token[:4]}"
    return UserPayload(
        name=f"{first_name} {last_name}",
        email=f"{prefix}_{token}@example.test",
        password=f"Pass!{token}",
        title="Mr",
        birth_date="15",
        birth_month="June",
        birth_year="1998",
        firstname=first_name,
        lastname=last_name,
        company="QA Portfolio Lab",
        address1="123 Test Automation Ave",
        address2="Suite 4B",
        country="United States",
        zipcode="90210",
        state="California",
        city="Los Angeles",
        mobile_number="5550109988",
    )


@dataclass(frozen=True)
class PaymentPayload:
    """Test card details for /payment form submission."""

    name_on_card: str
    card_number: str
    cvc: str
    expiry_month: str
    expiry_year: str


def build_test_payment(cardholder_name: str) -> PaymentPayload:
    """Return non-sensitive test card details for demo checkout."""
    return PaymentPayload(
        name_on_card=cardholder_name,
        card_number="4111111111111111",
        cvc="123",
        expiry_month="12",
        expiry_year="2028",
    )
