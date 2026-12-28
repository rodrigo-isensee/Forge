---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-forge-testes-mapa-mutante
commit: 40942ad472852fc27ba701ddda43203f2df5a634
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049 (PR 1896, a regra do forge-mutante no mapa de testes, E1.4234)

Aprovado, com uma recomendação não explorável. Diff lido inteiro: `28756934..40942ad4`, quatro arquivos.

- ci: 40942ad472852fc27ba701ddda43203f2df5a634 verde

afrouxamento real: não. A mudança só acrescenta dois módulos ao fim de uma regra do mapa; nenhuma recusa, limiar, teste ou mutante sai, e `bin/forge-testes` não está em `PROTEGIDOS` (`tests/catraca.py:48`). O deslocamento descrito no A1 é só no corte local, que é retorno antecipado: a suíte inteira segue obrigatória no CI do PR.

## Achados
- A1 (recomendado) bin/forge-testes:295 · não explorável: no diff que toca o forge-mutante e outro arquivo, os 81 testes novos ocupam vaga do teto de 1.000 e tiram outros módulos do corte local (37 de 651 pares; com hooks/doutor.py sai o test_hooks). O CI roda todos. O "nenhum sai" do PR só vale para o arquivo sozinho.

## Sondas

## Gatilhos
Gatilhos: nenhum da lista; o parecer foi pedido no brief por mexer na escolha dos testes locais.

## Detalhe dos achados
**O plano de `bin/forge-mutante` sozinho só ganha testes.** Comparei a ferramenta da base com a do head sobre a mesma árvore. Nos três planos entram os dois módulos e não sai nenhum: dirigido de 17 para 19 módulos, `--afetados` de 34 para 36, corte local de 14 para 16 (este sem a catraca nem o teste de custo). As outras regras do mapa são iguais e a parte antiga da regra mudada está intacta e na mesma ordem.

**A1, severidade informativa.** `corte_local` (`bin/forge-testes:988`) soma as regras dos arquivos na ordem do diff e só aceita cada módulo enquanto cabe no teto. Medi o par do `forge-mutante` com cada arquivo versionado de `bin/`, `hooks/`, `scripts/` e `.githooks/` e com cada módulo de `tests/`: em 37 dos 651 pares (medidos sem o teste de custo) algum módulo que entrava na base deixa de entrar. Dois pares foram confirmados pela linha de comando (`--afetados --listar`), com a ferramenta da base e a do head:

- com `hooks/doutor.py`, sai o `test_hooks`;
- com `scripts/jarvis-forge`, saem o `test_sempre_atual`, o `test_atualizar_tropecos` e o `test_jarvis_forge_sinal`.

Não há caminho de ataque: os módulos cortados são impressos no aviso da ferramenta, o teste local antes do envio é opcional e o merge exige a suíte inteira no CI. O efeito é só a falha aparecer mais tarde, no diff que toca os dois arquivos. Correção mínima: no corpo do PR, dizer que "nenhum sai" vale para o diff que só toca o `forge-mutante`. Se um dia pesar, o corte pode atender primeiro a regra de cada arquivo em rodízio. Esforço P. Dono: autor do PR.

**O valor esperado trocado não tira afirmação.** Em `tests/test_testes_tocados.py:713` a comparação segue por lista exata, com dois nomes a mais. Em `:812` a frase esperada segue inteira, com os dois nomes acrescentados e todos os módulos da base mantidos; em `:804` o repositório de brinquedo só ganha os dois arquivos. Nenhuma asserção foi removida nem trocada por outra mais fraca.

**Teste novo.** Rodei só o `test_forge_mutante_leva_os_testes_que_o_rodam_pelo_forge_abrir_pr`: passou. Ele confere os dois módulos nos três planos. A mutação da spec nova e a suíte são as do CI do head, verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, comparação local dos planos entre base e head, o teste novo e a leitura dos checks do PR. O diff não traz segredo, dependência, workflow nem execução nova de comando.
