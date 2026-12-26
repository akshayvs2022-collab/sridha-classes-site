from pathlib import Path
import unittest

SOURCE = Path("supabase/functions/sridha-ai-agent/index.ts").read_text(encoding="utf-8")

class MathAccuracyPromptTests(unittest.TestCase):
    def test_protocol_is_in_server_side_system_prompt(self):
        required = [
            "MATH ACCURACY PROTOCOL",
            "calculate u_x, u_y, v_x and v_y separately",
            "CR equations at a single point alone do not establish analyticity",
            "first partial derivatives of u and v exist and are continuous",
            "local angle preservation additionally requires f'(z) != 0",
            "independent method",
            "without self-corrections",
        ]
        for phrase in required:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, SOURCE)

    def test_existing_auth_and_provider_controls_remain(self):
        for phrase in [
            'supabase.auth.getUser()',
            '.eq("user_id", userData.user.id)',
            'OPENROUTER_API_KEY',
            'CLOUDFLARE_API_TOKEN',
            'saveAnswerError',
        ]:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, SOURCE)

if __name__ == "__main__":
    unittest.main()
