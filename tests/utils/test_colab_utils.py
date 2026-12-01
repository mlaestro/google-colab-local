import os
import logging

from google_colab_local.colab_utils.info_utils import get_subscription
from google_colab_local.constants import GOOGLE_COLAB_API_URL

log = logging.getLogger(__name__)

def test_get_subscription():
    token = os.environ.get('GOOGLE_COLAB_TOKEN')
    assert token is not None
    # print([k for k in os.environ if "COLAB" in k])
    session = {"access_token":token}
    subscription = get_subscription(session, GOOGLE_COLAB_API_URL)
    assert subscription is not None