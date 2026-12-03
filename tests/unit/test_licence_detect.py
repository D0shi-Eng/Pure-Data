from pure_data.licensing.detect import identify, identify_text


def test_spdx_header_wins():
    assert identify_text("SPDX-License-Identifier: GPL-2.0 WITH Linux-syscall-note\\n") == "GPL-2.0 WITH Linux-syscall-note"


def test_common_texts():
    assert identify_text("Permission is hereby granted, free of charge, to any person") == "MIT"
    assert identify_text("Apache License\\n  Version 2.0, January 2004") == "Apache-2.0"
    assert identify_text("Redistribution and use in source and binary forms ... Neither the name") == "BSD-3-Clause"


def test_unknown_is_not_guessed(tmp_path):
    (tmp_path / "LICENSE").write_text("All rights reserved.")
    assert identify(tmp_path) == ("NOASSERTION", "LICENSE")
    assert identify(tmp_path / "missing") == ("NOASSERTION", None)
