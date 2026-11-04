import os, subprocess, sys, time

def main():
    root=os.path.dirname(os.path.abspath(__file__))
    env=os.environ.copy(); env['PYTHONPATH']=root+os.pathsep+env.get('PYTHONPATH','')
    server=subprocess.Popen([sys.executable,'-m','server.server'],cwd=root,env=env)
    gateway=None
    try:
        time.sleep(1)
        if server.poll() is not None:
            raise RuntimeError('Backend failed to start. Check port 5050 and the traceback.')
        gateway=subprocess.Popen([sys.executable,'-m','frontend.web_mobile_gateway'],cwd=root,env=env)
        time.sleep(1)
        if gateway.poll() is not None:
            raise RuntimeError('Web gateway failed to start. Check port 5000 and the traceback.')
        print('CipherCloud started. Open http://127.0.0.1:5000',flush=True)
        print('Demo admin: admin / admin',flush=True)
        print('Test users: user1 / user1 | user2 / user2 | user3 / user3',flush=True)
        while server.poll() is None and gateway.poll() is None: time.sleep(.5)
    except KeyboardInterrupt:
        print('\nStopping CipherCloud...',flush=True)
    except RuntimeError as e:
        print('[ERROR]',e,flush=True)
    finally:
        for p in (gateway,server):
            if p and p.poll() is None: p.terminate()
        for p in (gateway,server):
            if p and p.poll() is None:
                try: p.wait(timeout=3)
                except subprocess.TimeoutExpired: p.kill()
        print('CipherCloud services stopped.',flush=True)
if __name__=='__main__': main()
