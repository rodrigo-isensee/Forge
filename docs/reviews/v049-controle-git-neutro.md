---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-controle-git-neutro
commit: cd1b1fcb410567070178de83f350e3ab5aa0c955
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049, leitura do git no controle, no decisor e no reuso da suíte (E1.3936)

## Achados
- A1 (recomendado) bin/forge_controle.py:78 · o código está certo, mas nenhum teste exercita a comparação com o HEAD quando o git falha: nos 97 testes dos três módulos ela só recebe 0 ou 1. Falta o caso com outro código e o mutante de `== 0`; os dois mutantes dessa linha trocam só opções do comando

## Parecer
Aprovado. O delta desde o parecer de `7b2a250` muda dois arquivos, `bin/forge-testes` e `tests/test_testes_tocados.py`, e fecha o bloqueante.

**A3 anterior (mapa de testes): fechado.** O `forge_decisor` ganhou linha própria em `bin/forge-testes:232`, antes da linha comum, que voltou ao texto da develop. O teste cobre os dois lados com plano exato: os outros módulos rodam o `FORGE_CHECK`, e o `forge_decisor` roda também `test_controle_git_neutro`. O nome dele continua na linha comum sem efeito, porque vale a primeira que casa.

**O módulo comum serve ao controle, ao decisor e ao reuso da suíte sem mudar o resultado?** Sim, salvo as duas diferenças já declaradas: quadro mudado só no índice sai `nada` em vez de `erro`, e submódulo de pasta cheia sai `nao-verificavel`. O delta não toca as leituras.

**Guardas, conferidas à mão no diff inteiro contra a develop.** Não há shell no diff. Cada condição e cada `except` novos de `bin/forge_controle.py`, `bin/forge_decisor.py` e `scripts/suite-paralela.py` têm mutante próprio, salvo a comparação do A1. É recomendado, e não bloqueante, porque não há defeito: fora de um repositório, a função responde `False`, como a docstring promete.

afrouxamento real: não. O delta só separa uma linha do mapa de testes, sem tirar teste de nenhum módulo. No PR inteiro, nenhuma regra, recusa ou limiar sai, e as duas isenções de mutante apontam uma condição que mudou de arquivo e segue provada lá.

**Provas**
- `tests.test_controle_git_neutro`, `tests.test_forge_controle`, `tests.test_decisor` e `tests.test_suite_reuso`: 111 testes, OK. `tests.test_testes_tocados.Mapa`: 27 testes, OK.
- `forge-mutante --cobertura` e `--conferir` contra a base: nenhuma condição descoberta, e o trecho de cada spec no lugar.
- CI do head (run 51625061146): suíte e as oito specs de mutação do diff verdes.
- A junção com a develop de hoje, simulada, não dá conflito.

- ci: cd1b1fcb410567070178de83f350e3ab5aa0c955 verde
