---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-teste-erro-interno-sem-versao
commit: 6d4de9a7f86c7b4f0f2ef4e4e8218bf39c864487
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052 (E900.163, PR 1757)

Diff lido contra a develop: `tests/test_hooks_pesado.py` (um teste) e o fragmento em `changelog.d/`. O hook e a spec de mutantes não mudam.

## Junção da develop
A junção de e79e0c23a foi limpa: o patch contra a develop é idêntico ao do head anterior, 3345a1f79 (mesmo `git patch-id`). Ela não trouxe mudança em `hooks/pesado.py`, `hooks/_comum.py`, `bin/forge_semaforo.py`, no teste nem na spec de mutantes desta guarda. O que entrou na develop depois dela também não os toca.

## Respostas ao brief
- **Causa ou sintoma:** causa. A anotação do job 160086280972 mostra `JSONDecodeError` onde o teste esperava `RecursionError`: a classe do erro dependia do limite do leitor de JSON. A entrada nova é um JSON válido e pequeno, com um `pid` que não cabe no inteiro do sistema; o erro nasce na conversão do argumento do `os.kill` em `pid_vivo` (`hooks/pesado.py:314`), sem limite de pilha no caminho.
- **Força do teste:** a mesma. `OverflowError` deriva de `ArithmeticError`, não de `ValueError` nem de `OSError`; `pid_vivo` só trata `ProcessLookupError` e `PermissionError`, e o erro chega à captura geral de `principal_da_rodada`. Pela leitura, estreitar essa captura para `ValueError` e `OSError`, o mutante declarado para ela em `tests/mutantes/v049-rodada-erro-interno-sem-vez-2.json`, deixaria o erro passar e o teste falharia. As três asserções seguem: código de saída, classe do erro no aviso e um só registro no `erros.log`.
- **Se o hook passar a tratar o pid grande:** o teste falha, em vez de passar sem provar nada.
- **Descrição do PR:** bate com o diff e declara o que não foi verificado.
- **Afrouxamento real:** não. Nenhuma asserção, regra ou configuração de teste saiu.

## Verificação
- `python3 -m unittest -v tests.test_hooks_pesado.ErroInternoNaRodada` neste head, no 3.14.4: 8 testes, OK.
- `gh pr checks 1757`: as 10 partes da suíte no 3.12, a instalação no 3.14 e a catraca verdes; pendente só o check que espera parecer. A rodada 51829374367 é deste head.
- Mutação não rodada neste review nem no CI do PR, que não muda spec: a morte do mutante é declaração do autor no PR.

- ci: 6d4de9a7f86c7b4f0f2ef4e4e8218bf39c864487 verde

## Parecer
Aprovado: o teste deixa de depender do limite do leitor de JSON e continua provando a captura geral.
