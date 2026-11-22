import asyncio
import time

async def prepare(val:int):
    print('prepare started')
    await asyncio.sleep(10)
    print('prep finished')
    return val


async def use(input: int) :
    print('use started')
    await  asyncio.sleep(5)
    print(f'use finished : {input**2}')
    return input**2

async def main():
    t0=time.time()
    p = asyncio.create_task(prepare(5))
    print('hell yea')
    r = asyncio.create_task(use(5))
    await r
    print('Yoye')
    p_val = await p
    print(f'took ------- {time.time()-t0 } sec')

asyncio.run(main())