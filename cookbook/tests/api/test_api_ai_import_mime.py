"""
Regression tests for AI-import data-URI MIME handling.

Tandoor attaches the uploaded file to the LiteLLM ``completion()`` call as an
OpenAI-style ``image_url`` content part with a ``data:<mime>;base64,...`` URI.
Vision providers — Gemini in particular — route unrecognised image MIME types
through their PDF/document decoder, producing the confusing error
"The document has no pages." for JPEG/HEIC uploads.

These tests pin the outgoing media types so the bug from #4027/#4173 cannot
silently regress: image uploads must produce lowercase image/* MIMEs, PDF
uploads must produce application/pdf, and HEIC bytes must be forwarded with
image/heic even when pillow-heif is not installed.
"""
import base64
import json
import re
from io import BytesIO
from unittest.mock import MagicMock, patch

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from PIL import Image

from cookbook.models import AiProvider


@pytest.fixture
def ai_provider(space_1):
    return AiProvider.objects.create(
        name='test_provider',
        space=space_1,
        api_key='test-key',
        model_name='test-model',
    )


@pytest.fixture
def ai_space(space_1, ai_provider):
    space_1.ai_provider = ai_provider
    space_1.save()
    return space_1


def _ai_response(payload):
    """Build a minimal LiteLLM ModelResponse-shaped mock."""
    response = MagicMock()
    response.choices = [MagicMock()]
    response.choices[0].message.content = json.dumps(payload)
    return response


def _build_image(fmt, size=(8, 8), color='red'):
    img = Image.new('RGB', size, color=color)
    buf = BytesIO()
    img.save(buf, format=fmt)
    buf.seek(0)
    return buf.read()


def _extract_image_part(call_kwargs):
    """Pull the image_url content part out of the recorded completion() call."""
    messages = call_kwargs['messages']
    assert len(messages) == 1, messages
    image_parts = [p for p in messages[0]['content'] if p.get('type') == 'image_url']
    assert len(image_parts) == 1, messages[0]['content']
    return image_parts[0]


def _parse_data_uri(uri):
    """Parse data:<mime>;base64,<payload> and return (mime, raw_bytes)."""
    match = re.match(r'^data:([^;]+);base64,(.*)$', uri)
    assert match, f'unexpected image_url format: {uri[:80]}'
    return match.group(1), base64.b64decode(match.group(2))


@pytest.fixture
def fake_recipe_response():
    return _ai_response({
        '@context': 'https://schema.org',
        '@type': 'Recipe',
        'name': 'Test Recipe',
        'recipeIngredient': ['1 cup test'],
        'recipeInstructions': ['Mix it'],
    })


@pytest.mark.django_db
class TestAiImportMime:
    """Outgoing LiteLLM payload must use canonical lowercase MIME types."""

    @patch('cookbook.views.api.completion')
    def test_jpeg_upload_uses_image_jpeg_mime(self, mock_completion, ai_space, a1_s1, fake_recipe_response):
        mock_completion.return_value = fake_recipe_response
        jpeg_bytes = _build_image('JPEG')
        upload = SimpleUploadedFile('test.jpg', jpeg_bytes, content_type='image/jpeg')

        a1_s1.post(
            reverse('api_ai_import'),
            {'ai_provider_id': ai_space.ai_provider.pk, 'file': upload},
        )

        mock_completion.assert_called_once()
        part = _extract_image_part(mock_completion.call_args.kwargs)
        mime, _ = _parse_data_uri(part['image_url'])
        # The pre-fix value was 'image/JPEG' (uppercase), which Gemini routes
        # through its PDF decoder. Lowercase is mandatory.
        assert mime == 'image/jpeg'

    @patch('cookbook.views.api.completion')
    def test_png_upload_uses_image_png_mime(self, mock_completion, ai_space, a1_s1, fake_recipe_response):
        mock_completion.return_value = fake_recipe_response
        upload = SimpleUploadedFile('test.png', _build_image('PNG'), content_type='image/png')

        a1_s1.post(
            reverse('api_ai_import'),
            {'ai_provider_id': ai_space.ai_provider.pk, 'file': upload},
        )

        part = _extract_image_part(mock_completion.call_args.kwargs)
        mime, _ = _parse_data_uri(part['image_url'])
        assert mime == 'image/png'

    @patch('cookbook.views.api.completion')
    def test_webp_upload_uses_image_webp_mime(self, mock_completion, ai_space, a1_s1, fake_recipe_response):
        mock_completion.return_value = fake_recipe_response
        upload = SimpleUploadedFile('test.webp', _build_image('WEBP'), content_type='image/webp')

        a1_s1.post(
            reverse('api_ai_import'),
            {'ai_provider_id': ai_space.ai_provider.pk, 'file': upload},
        )

        part = _extract_image_part(mock_completion.call_args.kwargs)
        mime, _ = _parse_data_uri(part['image_url'])
        assert mime == 'image/webp'

    @patch('cookbook.views.api.completion')
    def test_pdf_upload_uses_application_pdf_mime(self, mock_completion, ai_space, a1_s1, fake_recipe_response):
        mock_completion.return_value = fake_recipe_response
        # Minimal valid-enough PDF for the magic-byte check.
        pdf_bytes = b'%PDF-1.4\n%fake pdf body\n'
        upload = SimpleUploadedFile('test.pdf', pdf_bytes, content_type='application/pdf')

        a1_s1.post(
            reverse('api_ai_import'),
            {'ai_provider_id': ai_space.ai_provider.pk, 'file': upload},
        )

        part = _extract_image_part(mock_completion.call_args.kwargs)
        mime, payload = _parse_data_uri(part['image_url'])
        assert mime == 'application/pdf'
        assert payload == pdf_bytes  # PDFs must pass through unchanged

    @patch('cookbook.views.api.completion')
    def test_heic_bytes_use_image_heic_mime(self, mock_completion, ai_space, a1_s1, fake_recipe_response):
        """HEIC without pillow-heif must still be tagged image/heic (not application/pdf)."""
        mock_completion.return_value = fake_recipe_response
        # Minimal HEIC: ISO BMFF box header with ftyp 'heic'. No real picture
        # data — Gemini's image decoder would reject the bytes, but Tandoor's
        # job is to label them correctly so they hit the image code path.
        heic_bytes = b'\x00\x00\x00\x18ftypheic\x00\x00\x00\x00mif1heic'
        upload = SimpleUploadedFile('test.heic', heic_bytes, content_type='image/heic')

        a1_s1.post(
            reverse('api_ai_import'),
            {'ai_provider_id': ai_space.ai_provider.pk, 'file': upload},
        )

        part = _extract_image_part(mock_completion.call_args.kwargs)
        mime, _ = _parse_data_uri(part['image_url'])
        assert mime == 'image/heic'

    @patch('cookbook.views.api.completion')
    def test_unsupported_file_returns_400(self, mock_completion, ai_space, a1_s1):
        """Garbage bytes must not be silently mislabeled as application/pdf."""
        upload = SimpleUploadedFile('weird.bin', b'\x00not-an-image-or-pdf', content_type='application/octet-stream')

        response = a1_s1.post(
            reverse('api_ai_import'),
            {'ai_provider_id': ai_space.ai_provider.pk, 'file': upload},
        )

        assert response.status_code == 400
        mock_completion.assert_not_called()
