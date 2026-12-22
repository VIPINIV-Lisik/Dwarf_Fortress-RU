"""Run the recorded screen checks separately. Retain the full log for review."""
from common import *
import subprocess, time

def main():
    report=REP/'regression.log'
    jobs=(W/'tests-resume.txt').read_text('utf8').splitlines()
    failures=[]
    checked=0
    with report.open('w',encoding='utf8') as log:
        for line in jobs:
            if not line.strip() or line.startswith('#'):continue
            job,*args=line.split()
            assert re.fullmatch('test_[a-z0-9_]+[.]py',job)
            start=time.monotonic()
            result=subprocess.run([sys.executable,'-X','utf8',str(W/job),*args],cwd=ROOT,
                                  capture_output=True,encoding='utf8',errors='replace')
            detail=result.stdout+result.stderr
            status=result.returncode==0
            info=f'{job}  rc={result.returncode}  {time.monotonic()-start:.1f}s'
            log.write(info+'  '+' '.join(args)+'\n'+detail+'\n')
            log.flush()
            checked+=1
            if not status:failures.append(job)
            print(info,detail.strip()[-180:],flush=True)
        summary=f'Ran {checked} suites, nonzero exits: {failures}'
        log.write(summary+'\n')
        print(summary)
    return bool(failures)
if __name__=='__main__':sys.exit(main())
