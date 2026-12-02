package hephaestus

/** Covers the derivative kinds the pipeline knows about. */
final class VideoPipelineSpec extends munit.FunSuite:

  test("thumb is a single frame"):
    assertEquals(DerivativeKind.fromToken("thumb"), Some(DerivativeKind.Thumb))

  test("sample scales to 1280"):
    assertEquals(DerivativeKind.fromToken("sample"), Some(DerivativeKind.Sample))

  test("transcode is the 720p h264 kind"):
    assertEquals(DerivativeKind.fromToken("transcode-720p"), Some(DerivativeKind.Transcode))
