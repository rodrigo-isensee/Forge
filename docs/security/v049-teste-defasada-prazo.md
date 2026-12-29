---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-defasada-prazo
commit: 5258c358aa5f35c6f9d8cab372415af958cea59d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049 (PR 1908, prazo dos testes da ferramenta defasada)

Escopo: `tests/test_forge.py` e o fragmento de changelog, de `6430cd18` a `5258c358`.

- ci: 5258c358aa5f35c6f9d8cab372415af958cea59d verde

afrouxamento real: não. O prazo de 60 s para 300 s é o do subprocesso de uma classe de teste; nenhum controle era medido por ele, nenhuma asserção saiu e o comando travado continua a derrubar o teste.

## Gatilhos
Gatilhos: nenhum

## Achados

## Sondas

## Detalhe dos achados
Nenhum achado.

**O que mudou.** Só o prazo de `check` em `FerramentaDefasadaNoProjeto` (`tests/test_forge.py:4709`) e um teste novo. `bin/`, `hooks/`, `.github/`, `docs/regras/`, `tests/catraca.py` e `tests/config.json` estão iguais à base.

**Algum controle era medido pelos 60 s? Não.** Os testes da classe conferem código de saída e texto (bloqueio, aviso, silêncio), nunca duração. Os limites de tempo da própria ferramenta são constantes dela (`bin/forge-check:207`, `bin/forge-check:12150`) e não mudaram. Os testes que medem duração de propósito ficam em outros arquivos e não foram tocados.

**O travamento ainda derruba.** `test_comando_travado_derruba_o_teste` (`tests/test_forge.py:4711`) passa pelo mesmo `check` dos outros testes e fixa o teto de 300 s. Em cópia descartável, ele caiu nas três mudanças tentadas: chamada sem prazo, constante nula e constante acima de 300 s. A ferramenta que ele troca por um comando parado é a cópia da pasta temporária do teste, não a do repositório.

**Efeito aceito, sem perda de controle.** Uma lentidão entre 60 s e 300 s deixa de derrubar esta classe; isso não era requisito declarado dela. Num travamento geral, o teste com vários comandos em sequência pode passar do teto de 20 min do job da suíte (`.github/workflows/ci.yml`). O job cai do mesmo jeito: a falha continua fechada, só demora mais.

**Texto público.** O diff e a descrição do PR são neutros: sem segredo, dado pessoal ou nome de projeto.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head verde, com a suíte inteira, a instalação e a mutação; pendente só o check que espera o parecer. Rodada aqui a classe `FerramentaDefasadaNoProjeto`: 11 testes, OK. Varredura de segredos por ferramenta não rodou; o diff foi lido por inteiro.
