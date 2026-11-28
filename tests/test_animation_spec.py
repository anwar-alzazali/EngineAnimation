import unittest

from engineanimation import AnimationSpec, Keyframe, Track


class AnimationSpecTests(unittest.TestCase):
    def valid_spec(self):
        return AnimationSpec(
            schema_version="1.0",
            name="uji-gerak",
            fps=24,
            frame_start=1,
            frame_end=24,
            tracks=(
                Track(
                    target="karakter_a/tulang/lengan_kiri",
                    channel="rotation",
                    keyframes=(
                        Keyframe(1, [0.0, 0.0, 0.0]),
                        Keyframe(24, [0.0, 0.0, 0.5]),
                    ),
                ),
            ),
        )

    def test_spec_valid(self):
        self.valid_spec().validate()

    def test_rejects_invalid_fps(self):
        spec = self.valid_spec()
        invalid = AnimationSpec("1.0", "uji", 0, 1, 24, spec.tracks)
        with self.assertRaisesRegex(ValueError, "FPS"):
            invalid.validate()

    def test_rejects_duplicate_frames(self):
        spec = self.valid_spec()
        track = Track("aktor", "rotation", (Keyframe(1, 0), Keyframe(1, 1)))
        invalid = AnimationSpec("1.0", "uji", 24, 1, 24, (track,))
        with self.assertRaisesRegex(ValueError, "unik"):
            invalid.validate()

    def test_rejects_unknown_interpolation(self):
        track = Track(
            "aktor", "rotation",
            (Keyframe(1, 0, "SPLINE"), Keyframe(24, 1)),
        )
        invalid = AnimationSpec("1.0", "uji", 24, 1, 24, (track,))
        with self.assertRaisesRegex(ValueError, "Interpolasi"):
            invalid.validate()


if __name__ == "__main__":
    unittest.main()
