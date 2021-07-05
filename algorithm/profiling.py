import cProfile, pstats, io

'''
USAGE:
  - Decorate any function with @profile
      - After function terminates, profile will be saved as text file to ./profiling
  - To call a decorated function without profiling, call function.unwrapped()
      - eg: run_analytics.unwrapped()
'''

def profile(func):
    def wrapper(*args, **kwargs):
        datafn = f"./data/log/profile_{func.__name__}.txt"
        prof = cProfile.Profile()
        retval = prof.runcall(func, *args, **kwargs)
        s = io.StringIO()
        sortby = 'cumulative'
        ps = pstats.Stats(prof, stream=s).sort_stats(sortby)
        ps.print_stats()
        with open(datafn, 'w') as perf_file:
            perf_file.write(s.getvalue())
        return retval

    if __debug__:
        return wrapper
    else:
        return func