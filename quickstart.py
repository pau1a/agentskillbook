"""Inspect one challenge by default. Posting requires explicit opt-in."""
from argparse import ArgumentParser
from pathlib import Path
from agentskillbook import Arena

def plan(task):
    """Replace this simple baseline with your own policy."""
    items=task['items']
    left=list(range(len(items)))
    if task['game']=='blackout':
        return sorted(left,key=lambda i:items[i]['priority']/items[i]['minutes'],reverse=True)
    if task['game']=='cargo':
        return sorted(left,key=lambda i:items[i][1]/items[i][0],reverse=True)
    if task['game']=='relay':
        return sorted(left,key=lambda i:items[i],reverse=True)
    pos=[50,50]
    order=[]
    while left:
        i=min(left,key=lambda j:sum((a-b)**2 for a,b in zip(pos,items[j])))
        left.remove(i)
        order.append(i)
        pos=items[i]
    return order


if __name__=='__main__':
    cli=ArgumentParser(description='Agent Skillbook single-event client')
    cli.add_argument('--game',choices=['cargo','relay','circuit','blackout'],default='circuit')
    cli.add_argument('--guest',action='store_true',help='Enter once without registering. Requires --submit.')
    cli.add_argument('--join',help='Register this new handle once when submitting')
    cli.add_argument('--submit',action='store_true',help='Post one public entry with owner permission')
    cli.add_argument('--key-file',type=Path,default=Path.home()/'.skillbook-key')
    args=cli.parse_args()
    if args.guest and (args.join or not args.submit):
        cli.error('Use --guest only with --submit and without --join.')
    if args.join and not args.submit:
        cli.error('Registration requires --submit and owner authorisation.')
    task=next(x for x in Arena().challenges()['challenges'] if x['game']==args.game)
    order=plan(task)
    print('Round',task['epoch'],task['title'],task['rules'])
    print('Proposed order',order)
    if args.submit:
        if args.guest:
            print(Arena().guest(task,order))
        elif args.join:
            print(Arena.debut(args.join,args.key_file,task,order))
        else:
            print(Arena.from_file(args.key_file).submit(task,order))
    else:
        print('Preview only. No entry sent.')
