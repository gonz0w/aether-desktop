# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
# Developer entry points; production builds remain Meson / ./build.
.PHONY: check lint test verify hooks test-aether test-build test-metadata test-source

check:
	python3 tools/maintenance/check_repo.py

lint:
	git diff --check
	git diff --cached --check
	python3 -m py_compile tools/maintenance/check_repo.py
	sh -n .githooks/pre-commit

# Focused edit checks. Full discovery below remains the shared checkpoint.
test-aether:
	python3 -B tools/temper/run_retained.py maintenance_aether -- python3 -m unittest discover -s tools/maintenance/tests -p 'test_aether_*.py' -v

test-build:
	python3 -B tools/temper/run_retained.py maintenance_build -- python3 -m unittest discover -s tools/maintenance/tests -p 'test_build_*.py' -v

test-metadata:
	python3 -B tools/temper/run_retained.py maintenance_metadata -- python3 tools/maintenance/tests/test_metadata.py -v

test-source:
	python3 -B tools/temper/run_retained.py maintenance_source -- python3 tools/maintenance/tests/test_source.py -v

test:
	python3 -B tools/temper/run_retained.py maintenance -- python3 -m unittest discover -s tools/maintenance/tests -v
	python3 -B tools/temper/run_retained.py test_profile_report -- python3 tests/test_profile_report.py
	python3 -B tools/temper/run_retained.py test_session_observer -- python3 tests/test_session_observer.py
	python3 -B tools/temper/run_retained.py test_session_kernel -- python3 tests/test_session_kernel.py
	python3 -B tools/temper/run_retained.py test_session_gc -- python3 tests/test_session_gc.py
	python3 -B tools/temper/run_retained.py test_session_x_errors -- python3 tests/test_session_x_errors.py
	python3 -B tools/temper/run_retained.py test_desktop_session_observation -- python3 tests/test_desktop_session_observation.py
	python3 -B tools/temper/run_retained.py test_session_workload -- python3 tests/test_session_workload.py
	python3 -B tools/temper/run_retained.py test_contrast_fixture_cli -- python3 tests/test_contrast_fixture_cli.py
	python3 -B tools/temper/run_retained.py test_native_gate -- python3 tests/test_native_gate.py
	python3 -B tools/temper/run_retained.py test_ci_assets -- python3 tests/test_ci_assets.py
	python3 -B tools/temper/run_retained.py test_qemu_storage -- python3 tests/test_qemu_storage.py
	python3 -B tools/temper/run_retained.py test_ci_png -- python3 tests/test_ci_png.py
	python3 -B tools/temper/run_retained.py test_go_sdk_recipe -- python3 tests/test_go_sdk_recipe.py

verify: check lint test

hooks:
	git config core.hooksPath .githooks
