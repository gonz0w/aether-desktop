mfl_link_args = []
if meson.get_external_property('aether_process', false)
    mfl_link_args = [
        '-Wl,--wrap=evsig_init_',
        '-Wl,--wrap=evutil_make_internal_pipe_',
        '-Wl,--wrap=gettimeofday',
    ]
endif

fvwm_mfl = executable(
    'FvwmMFL',
    sources: ['FvwmMFL.c', 'stream.c', 'request.c', 'aether_ipc_check.c'],
    dependencies: all_compile_deps + [summary_depvals['libevent']],
    include_directories: includedirs,
    install_dir: fvwm_moduledir,
    install: true,
    link_with: libfvwm3,
    link_args: mfl_link_args,
)
