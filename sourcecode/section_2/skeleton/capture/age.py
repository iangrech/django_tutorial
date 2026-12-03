"""Age helper stubs.

TODO: implement exact completed years and months without dateutil.  Think about
birthdays and month ends: for example, 31 January to 28 February is one
completed month in a non-leap year.

The final page must render exactly:
    <first> <surname> from <country> is <YY> yrs and <MM> months old.
"""


def completed_age(birth_date, on_date=None):
    """Return an object or tuple containing completed years and months."""
    # TODO: calculate the age.  Consider what to do with future dates.
    raise NotImplementedError("Implement completed_age for Challenge 1/2.")


def age_sentence(first_name, surname, country, birth_date, on_date=None):
    """Return the exact result sentence."""
    # TODO: call completed_age and format the sentence.
    raise NotImplementedError("Implement age_sentence.")
