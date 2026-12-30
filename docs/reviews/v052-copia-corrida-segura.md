---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-corrida-segura
commit: 0588bceeaf5e0747a3c5608ab7e8533e0c32d567
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, sobra da instalação apagada só dentro da cópia (E900.914, PR 1980)

## Parecer
**Aprovado**, sem achados. A remoção da sobra passa a ir pela pasta aberta e conferida, e não mais pelo caminho, que podia ser trocado no meio.

afrouxamento real: não. A mudança só acrescenta uma conferência antes de apagar: nada que antes ficava passa a sair, e nenhuma regra, teste ou guarda foi removido.

- ci: 0588bceeaf5e0747a3c5608ab7e8533e0c32d567 verde

Run 52623095060: as 10 partes da suíte no Python 3.12, a instalação no 3.14 e a mutação da spec do diff verdes.

### Os dois pontos estão cobertos?
Sim. O `<pasta>.novo` é apagado em dois lugares do `bin/forge-copia`: no início (`sem_sobra`) e quando o clone de blocos falha (`pelo_novo`). Os dois usam `preso_no_lugar`, e cada um tem teste e mutante próprios.

- A pasta é aberta sem seguir link, e o caminho que o kernel informa para ela tem de ser igual ao pedido. Isso pega também o link num nível acima.
- A troca depois da conferência não desvia a remoção, que segue presa à pasta já aberta. Há teste com a troca nessa janela.
- A comparação não recusa cópia legítima: a pasta vem de `achar_lockfile`, que já a devolve com os links resolvidos.

### Serve no Python mais antigo aceito?
Sim. O mínimo é o 3.12 (README), e a suíte do CI, com o módulo novo, roda nele. A remoção usa o caminho em `/proc/self/fd`, sem depender de parâmetro novo da biblioteca. Aqui só há o 3.14: o 3.12 foi conferido pelo CI, não à mão.

### Sem `/proc`, ou sem como conferir
A sobra fica e a cópia instala a própria. Simulei a falha da leitura em `/proc/self/fd` nos dois pontos: nada foi apagado, nenhum erro subiu e, no do início, nenhum descritor ficou aberto. No comando inteiro, o teste de ponta a ponta mostra o aviso e a instalação própria no caso da pasta trocada; sem `/proc`, conferi as funções, não o comando inteiro.

### O módulo de teste sem `COBRE`
Aceitável. O módulo fica fora só do plano local de testes afetados do `bin/forge-copia`; a suíte do CI do PR o roda, e a spec de mutantes o cita. O comentário do `bin/forge-testes` ainda pede para não declarar esse arquivo, embora outros módulos já o declarem. Acertar isso é de item próprio, já anotado pelo autor.

### Testes rodados aqui
`python3 -m unittest -q tests.test_forge_copia_sobra`: 8 testes, OK.
