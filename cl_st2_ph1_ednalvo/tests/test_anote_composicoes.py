import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import anote_composicoes as annotation


class AnnotationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "input"
        self.source.mkdir()
        self.prompt = self.root / "prompt.md"
        self.tagset = self.root / "tagset.md"
        self.prompt.write_text("prompt", encoding="utf-8")
        self.tagset.write_text("tagset", encoding="utf-8")
        args = annotation.build_arg_parser().parse_args([
            "--input-dir", str(self.source), "--output-dir", str(self.root / "output"),
            "--prompt", str(self.prompt), "--tagset", str(self.tagset),
        ])
        self.config = annotation.make_config(args)

    def process(self, source, client):
        return annotation.process_one_file(source, config=self.config, client=client,
            prompt_text="prompt", prompt_sha256="p", tagset_text="tagset",
            tagset_sha256="t", environment_metadata={})

    def test_default_and_provider_requests(self):
        self.assertEqual(self.config.model, "gpt-6.2-sol")
        client = SimpleNamespace(responses=SimpleNamespace(create=Mock(return_value=SimpleNamespace(output_text="word {1}"))))
        result = annotation.call_llm_with_retries(client, config=self.config, prompt="text")
        self.assertFalse(result[2])
        self.assertNotIn("temperature", client.responses.create.call_args.kwargs)
        gemini = SimpleNamespace(models=SimpleNamespace(generate_content=Mock(return_value=SimpleNamespace(text="word {1}"))))
        annotation.call_gemini_with_retries(gemini, model="gemini-4-neon", prompt="text", max_retries=0, retry_backoff_seconds=0)
        self.assertEqual(annotation.model_family("gemini-4-neon"), "gemini")
        self.assertEqual(gemini.models.generate_content.call_args.kwargs["model"], "gemini-4-neon")

    def test_reviewed_layout_resume_and_hash(self):
        source = self.source / ("doc_" + "a" * 64 + ".txt")
        source.write_text("composição", encoding="utf-8")
        client = SimpleNamespace(responses=SimpleNamespace(create=Mock(return_value=SimpleNamespace(output_text="palavra {1}"))))
        self.assertEqual(annotation.discover_input_files(self.config), [source])
        result = self.process(source, client)
        output = annotation.output_path_for_input(self.config, source)
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["output_sha256"], annotation.sha256_text(output.read_text(encoding="utf-8")))
        self.assertEqual(self.process(source, client)["status"], "skipped_existing")
        output.write_text("", encoding="utf-8")
        self.assertEqual(self.process(source, client)["status"], "success")
        self.assertEqual(client.responses.create.call_count, 2)

    def test_collisions_and_overlapping_directories_rejected(self):
        (self.source / "a.txt").write_text("a")
        (self.source / "a.md").write_text("## Redação\na")
        with self.assertRaises(annotation.ConfigurationError):
            annotation.discover_input_files(self.config)
        from dataclasses import replace
        with self.assertRaises(annotation.ConfigurationError):
            annotation.validate_config(replace(self.config, output_dir=self.source / "out"))

    def test_incomplete_response_does_not_replace_existing_output(self):
        from dataclasses import replace
        source = self.source / "doc.txt"
        source.write_text("text")
        self.config.output_dir.mkdir()
        output = self.config.output_dir / "doc.txt"
        output.write_text("previous")
        self.config = replace(self.config, reprocess=True, max_retries=0)
        client = SimpleNamespace(responses=SimpleNamespace(create=Mock(return_value=SimpleNamespace(output_text="partial", status="incomplete"))))
        self.assertEqual(self.process(source, client)["status"], "failed")
        self.assertEqual(output.read_text(), "previous")

    def test_markdown_and_ambiguous_start(self):
        from dataclasses import replace
        for directory in (self.source / "a", self.source / "b"):
            directory.mkdir()
            (directory / "same.md").write_text("# Header\n## Redação\nTexto\n## Other\nignore", encoding="utf-8")
        self.assertEqual(annotation.read_composition_text(self.source / "a" / "same.md"), "Texto")
        with self.assertRaisesRegex(annotation.ConfigurationError, "ambiguous"):
            annotation.discover_input_files(replace(self.config, start_filename="same.md"))

    def test_temperature_fallback_and_empty_response(self):
        create = Mock(side_effect=[Exception("Unsupported parameter: temperature"), SimpleNamespace(output_text="a {1}")])
        client = SimpleNamespace(responses=SimpleNamespace(create=create))
        text, _, sent = annotation.call_openai_with_retries(client, model="gpt-test-annotation", prompt="p", temperature=0, max_retries=0, retry_backoff_seconds=0)
        self.assertEqual(text, "a {1}")
        self.assertFalse(sent)
        self.assertNotIn("temperature", create.call_args.kwargs)
        client.responses.create = Mock(return_value=SimpleNamespace(output_text=" "))
        with self.assertRaises(RuntimeError):
            annotation.call_openai_with_retries(client, model="gpt-6.2-sol", prompt="p", temperature=0, max_retries=0, retry_backoff_seconds=0)


if __name__ == "__main__":
    unittest.main()