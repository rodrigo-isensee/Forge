---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-controle-git-neutro-2
commit: d3a4f9400c5fc2aa8e37fd8f42fa5ed0d23031ef
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v049 (PR 1742, estado da árvore antes e depois da suíte, E1.3977)

## Gatilhos
Gatilhos: controle do Forge (`scripts/suite-paralela.py`, a conferência da árvore pela suíte).

## Conclusão
**Veredito: reprovado**, porque sobra perda que o PR não declara. A leitura pelo `git status` protegido resolveu o que as rodadas anteriores apontaram, e nenhum programa da cópia rodou.

**afrouxamento real: sim.** Em 516 casos meus, 69 reprovam na develop e aqui passam:

| Situação | Casos | No PR |
|---|---|---|
| As cinco declaradas, nos 7 lugares | 35 | declarada, à espera do dono |
| `.gitmodules` que o git não consegue ler, com submódulo no índice (cheio, vazio ou apagado) | 12 | **não declarada (A7)** |
| Submódulo de pasta já apagada, que a config ou o `.gitmodules` passa a esconder durante a suíte | 9 | **não declarada (A7)** |
| `core.hooksPath` sem valor na config do usuário, já antes da suíte | 7 | **não declarada (A8)** |
| `core.quotePath` do usuário muda, com arquivo novo de nome acentuado | 3 | **não declarada (A8)** |
| Monitor retirado da config do usuário, e aparece a mudança que ele escondia | 3 | **não declarada (A8)**: o PR só fala do programa |

As cinco declaradas não pesaram no veredito: aceitar ou não é do dono. As do A7 e do A8 já passavam no head anterior; não nasceram nesta volta.

**No Forge de hoje o A7 não aparece**, porque ele não tem submódulo. O A8 não depende de submódulo, só da config do usuário.

## Achados
- A7 (bloqueante) scripts/suite-paralela.py:543 · Submódulo de pasta vazia ou apagada fica fora da comparação de config e `.gitmodules`, e `.gitmodules` ilegível não reprova. A develop reprova as duas situações, aqui passam (21 casos), e o PR não as declara.
- A8 (recomendado) scripts/suite-paralela.py:547 · Sem submódulo nem arquivo com filtro, a config do usuário não é comparada: três situações dela reprovam na develop e aqui passam (13 casos). Corrigir ou declarar; o PR diz que só cinco sobram e que todas vêm de não rodar programa.

## Sondas
- S1 · submódulo no índice e `.gitmodules` com a linha `[z`, já no commit; nada muda durante a suíte · espera: reprova, como na develop · obtido: nenhuma reprovação
- S2 · pasta do submódulo apagada antes; durante a suíte, `git config --global diff.ignoreSubmodules all` · espera: reprova, como na develop · obtido: nenhuma reprovação
- S3 · pasta do submódulo apagada antes; durante a suíte, commit só do `.gitmodules` com `ignore = all` · espera: reprova, como na develop · obtido: nenhuma reprovação

## Detalhe dos achados
**A7.** Severidade baixa: enfraquece um controle de integridade num arranjo raro. Caminho: um teste da suíte grava a regra que esconde o submódulo apagado, ou estraga o `.gitmodules` por commit, e a suíte fecha verde. A causa é que `fechados` só traz submódulo de pasta não vazia, e o `git status` protegido, com a opção fixa de submódulo, não lê o `.gitmodules`. Correção mínima: usar ali todos os submódulos do índice, não só os de `fechados`, e ler o `.gitmodules` pelo git protegido (`config --list --file`), com reprovação se a leitura falhar. Num protótipo de rascunho, as formas do A7 que testei passaram a reprovar; não rodei a suíte de testes sobre ele. Esforço P. Dono: autor do PR.

**A8.** Severidade baixa. Os 13 casos são os três últimos da tabela. No `core.quotePath`, só muda a forma de escrever o nome: a árvore é a mesma. No `core.hooksPath` sem valor, a develop reprova porque o git dela recusa a config. O do monitor tem a mesma causa da quinta situação declarada, e basta ampliar o texto dela. Os outros dois não vêm de rodar programa. Esforço P. Dono: autor do PR.

## Respostas às perguntas do brief
1. **O `git status` no submódulo e nos aninhados roda programa da cópia?** Não, no que medi. O programa plantado rodou na develop em 112 dos 516 casos e aqui em nenhum. Entraram filtro, monitor e gancho, em config própria, do usuário, incluída e incluída por condição (pasta e ramo), e filtro de nome vazio ou com `=`. O teste do autor cobre também filtro por processo, comparador e assinatura. Gancho definido pela config, do git 2.54 em diante, não foi medido: aqui é o 2.53.
2. **A4 e A5 fechados?** Sim. A definição do filtro trocada, retirada ou criada na config do usuário reprova nos 7 lugares; o programa que muda está declarado. A cópia como subpasta reprova como a cópia no topo.
3. **A contagem de 35 confere?** Sim: refiz as 5 situações nos 7 lugares com cenários meus, e as 35 reprovam na develop e passam aqui. Não refiz os 670 casos do autor.
4. **Sobra situação fora das cinco?** Sim, as do A7 e do A8.

## Achados da rodada anterior
- A2 (estado do git do submódulo): corrigido pela leitura com o próprio git. O A7 é outra causa: o submódulo sem conteúdo e o `.gitmodules`.
- A3 (submódulo já ilegível antes): corrigido; reprova sempre.
- A4 e A5: corrigidos.
- A6 (texto e rótulo): corrigido. O rótulo saiu e o fragmento descreve a leitura nova; a frase das cinco situações segue no A8.

## Provas executadas
- Delta lido: `a7277c53c..d3a4f9400`, no domínio só `scripts/suite-paralela.py`.
- Comparação: `estado_da_arvore` e `conferir_arvore` da develop (`2ded76de5`; o script não mudou nela desde então) e deste commit, em repositório de brinquedo. Reprova nos dois: 330. Passa nos dois: 81. Só reprova aqui: 36. Só reprova na develop: 69.
- `test_controle_git_neutro`, na minha cópia: 66 testes, OK.
- CI deste commit (run 51945916731): as dez partes da suíte, as verificações longas, a instalação, a catraca e as quatro specs de mutação do diff verdes; só `bateria` pendente, à espera do parecer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O diff não toca dependência, workflow nem credencial. Li o diff e não vi segredo; não rodei varredor de segredos. Não medi mudança na config do git do sistema, lacuna que o PR já declara.
