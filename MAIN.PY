def main():
    
    def get_name(default='user'):
        x=str(input('whats ur name :- ' ))
        if x =='':
            return default
        else:
                return x
    def hello(to):
        print(f"hello, {to} what do u want :- ")
   
    to= get_name()
    hello(to)


if __name__=='__main__':
    main()
    
    