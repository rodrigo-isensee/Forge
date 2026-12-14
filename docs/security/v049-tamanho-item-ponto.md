---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-tamanho-item-ponto
commit: 5054eb9f812efebe67920b5f10bc519ecd3e7cf4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
afrouxa: não
---
# Review de segurança: v049-tamanho-item-ponto (E1.2109, PR 1476)

Diff `e6d2e21b..5054eb9f`, cinco commits: a função `sem_pontuacao_do_fim` usada por `itens_da_linha` (`bin/forge_tamanho.py:204-216`), os casos novos em `tests/test_forge_tamanho.py`, a spec `tests/mutantes/v049-tamanho-item-ponto.json` (quatro mutantes na guarda `bin/forge_tamanho.py:208`) e o fragmento do changelog. Sem workflow, dependência nem segredo. `bin/forge_tamanho.py` é PROTEGIDO e está em `DIA_A_DIA` (`tests/catraca.py:1368`): este parecer decide o C8.

## Gatilhos
Gatilhos: controle do Forge que analisa entrada (a linha `arquivos:` do corte da entrega grande em partes, H10), arquivo PROTEGIDO.

## Afrouxamento (C8)
Decisão pela evidência: a mudança não afrouxa, só recusa mais.
- **Só recusa mais.** A saída de `sem_pontuacao_do_fim` muda frente ao `re.sub` antigo num caso só: o resto tirado começa com `.` e a base é vazia ou termina em `/`. Aí devolve `base + "."`, isto é, `.` ou `<pasta>/.`, e o `posixpath.basename` disso é sempre `.`, que `chave_do_item` recusa (`bin/forge_tamanho.py:229`). O antigo devolvia `""` (o item sumia da linha) ou `<pasta>/` (recusado pela barra, `:227`). Nenhuma saída nova ganha chave.
- **Nada antes recusado passa a ser aceito.** Gerador local exaustivo: 11.111.110 linhas de 1 a 7 símbolos sobre `a`, `/`, `.`, crase, aspas simples e duplas, `;`, espaço, `*` e o acento combinante U+0301, comparando o parser antigo com o do head (recusa da linha e conjunto de chaves): 0 linhas que eram recusadas e passam, 0 conjuntos de chaves mudados, 388.848 linhas que passavam e agora são recusadas (ex.: `a .`, `a;.`, `.;a`, onde o `.` antes sumia).
- **A função nova não abre caminho para burlar a divisão.** Ela não decide aceite: só preserva o `.` que antes sumia, e o item preservado cai na falha fechada de `partes_com_arquivo_em_comum` (`:243-245`). O conjunto de chaves comparadas entre as partes fica igual ao antigo, então nenhuma colisão entre partes deixa de aparecer. O caso que antes vazava era o contrário: `bin/z.py .` tirava o `.` (a raiz) e a parte passava sem recusa; agora é recusada. Sem import novo nem nome de carga dinâmica no arquivo (só `re` e fatiamento de texto).

## Ataques
- **O `.` ou `..` sozinho some da linha e a raiz entra calada na parte:** fechado no head. `.` e `..` agora chegam como `.` e são recusados; `test_glob_ou_pasta_recusa_sem_comparar` cobre `.` e `bin/.` com outro arquivo na linha.
- **Ponto de frase depois do arquivo (`bin/x.py.`, `` `bin/x.py`. ``) vira item distinto e esconde arquivo em comum:** segue saindo; `test_ponto_de_frase_sai_e_o_ponto_que_e_pasta_fica` prova `bin/x.py` como chave.
- **Outra pontuação depois da barra (`bin/;`, `` `skills/`. ``) vira item novo aceito:** não; só o ponto é mantido e só após barra ou sozinho (o mutante da spec que troca `startswith(".")` por qualquer resto em `:208` morre).
- **Mutação à mão** (cópia própria, arquivo restaurado por escrita do conteúdo original, árvore limpa depois): os quatro mutantes da spec em `:208` morrem, com 5, 2, 1 e 3 falhas na ordem do arquivo. No head, `tests.test_forge_tamanho` passa (74 testes OK).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do 5054eb9f verde (suíte 1-10, bateria, catraca conferência, instalação, teto de pulados); pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`; os pulados são os jobs de push na develop.
- ci: 5054eb9f812efebe67920b5f10bc519ecd3e7cf4 verde

Ferramentas: leitura estática do diff, gerador exaustivo local (antigo contra head), unittest da classe e os quatro mutantes da spec aplicados à mão. Sem varredura de segredo nem de dependência: o diff não traz segredo, dependência nem workflow.
