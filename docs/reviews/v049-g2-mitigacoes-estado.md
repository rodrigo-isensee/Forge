---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-mitigacoes-estado
commit: 952b4122bbe3d41f3858c9d91163be44dd540fcc
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.461, PR 1222, estado das mitigações cortadas do G2)

Sou uma instância diferente da autora (a entrega foi a E1.455). Este review corre em paralelo com os outros portões da classe, no mesmo head. A entrega é só documentação (classe T).

## Escopo lido
- Diff `181afe19..952b4122`, um commit em Conventional Commits, em português (`952b4122`, `docs(security): ...`):
  - `docs/security/ameacas/g2-parecer-status.md` (+24 -3): a seção 10 nova (tabela das 7 mitigações e 10.1, o que ainda segura o G2.2), uma linha de estado na seção 9 e 3 marcadores antigos trocados (linha T9 da seção 2 e as linhas M9.3 e M9.2 da seção 3).
  - `changelog.d/v049-g2-mitigacoes-estado.md`, fragmento novo (`R-CONTRIB`); `CHANGELOG.md` e versão intocados.
- Sem código: o teto H1 e os mutantes não se aplicam.

## Conferência na develop 181afe19
Cada mitigação dada como feita, contra `git log 181afe19` e as linhas citadas (a cópia é o head, e o diff não toca código, então as linhas são as da develop):
- **#1161** (`55810d1c`), **#1170** (`4193061f`), **#1175** (`e8c3cde8`), **#1202** (`32df55bf`), **#1205** (`9fe4a1a1`): os cinco merges são ancestrais de `181afe19` (`git merge-base --is-ancestor`, todos 0).
- **M4.1**: `REGISTRO` em `bin/forge_pareceres.py:22`; leitura em `:87` e escrita em `:107`, as duas com `O_NOFOLLOW`. `test_c5_registro_forjado_com_status_sem_comentario_integro_recusa` está em `tests/test_forge_pareceres.py:436`. O resto [B] remete à seção 8, como a seção 2 já dizia.
- **M9.2**: `test_autoria_jsonl_trava_na_sessao_do_forge` em `tests/test_conformidade_pareceres.py:397`; os três testes irmãos existem (`:301`, `:321`, `:432`).
- **M9.3**: `test_c11_autor_do_codigo_publica_review_nao_vale` em `tests/test_forge_pareceres.py:1048`; os outros três `test_c11_*` citados existem.
- **M18.1**: o `REMOTO` em `bin/forge_pareceres.py:18` não aceita `http://`; `test_c23_sem_origin_ou_origin_fora_das_formas` (`:298`) traz dois casos `http://`; `test_c23_post_vai_ao_repositorio_do_origin` está em `:308`.
- **M10.1** e **M4.2**: `publicar_pela_copia` e `pareceres_pela_copia` em `hooks/conformidade.py:3035` e `:3049`; `GRAVA_PARECER_POR_API` em `:188`; os testes `test_c12_*` e `test_c21_*` citados existem; `hooks/conformidade.py` está em `PROTEGIDOS` (`tests/catraca.py:49`); `test_c21_status_pelo_python_nao_vale_na_leitura` em `tests/test_forge_pareceres.py:443`.
- **M10.2**: `lista_fechada` lê o ref local quando o `ls-remote` sai vazio (`bin/forge_pareceres.py:341` e `:348`). Ela devolve None sem o arquivo, e `git ls-tree 181afe19 .github/pareceres-lista-fechada.json` sai vazio, então a leitura está dormente, como a seção diz.

## Checklist
1. **Pedido.** A seção 10 dá o estado das 7 (4 feitas, M10.1 [B], M4.2 opcional com decisão do dono, M10.2 com o A2 do #947) e o que segura o G2.2 (M10.2 e M20.2). Os 3 marcadores passam a "feita, seção 10". O diff não faz nem mais nem menos que o item.
2. **Regras e afrouxamento.** As 3 linhas removidas voltam idênticas, com o marcador acrescentado no fim; nenhum texto de mitigação, reversão ou lacuna das seções 2, 3, 8 e 9 sai ou muda. M10.1 continua [B] até o G4, como já estava na seção 2, e a troca da extração é dada como não proposta. M4.2 mantém o bloqueio do que o hook modela, e o corte é só o aviso. M10.2 segue aberta e segurando a virada. Nenhum risco aceito novo. A condição da seção 9 ("C1 e C3 integrados") está cumprida pelos #1161 e #1170, conferidos acima. `R-NEUTRO`: nada específico de projeto.
3. **Legibilidade.** Cada linha da tabela traz estado, PR com sha e `arquivo:linha` conferível; a 10.1 separa o que segura do que não segura.
9. **Commits.** Um commit limpo, com a etapa na mensagem.
11. **Testes de ausência.** Não há teste novo nem alterado; os nomes de teste citados no texto existem na develop.

## Verificações
- ci: 952b4122bbe3d41f3858c9d91163be44dd540fcc verde

`gh pr checks 1222` no head `952b4122` (run 47514319704): todos os checks em `pass` (instalação, suíte 1 a 10, verificações longas, passos, python 3.14, teto de pulados, árvore provada, catraca (conferência)). Fica de fora `bateria (espera parecer)`, que espera o parecer. Não rerrodei o SHA.
- Testes afetados: `forge-check docs --base develop`, rc=0.

## Parecer
Aprovado. A seção 10 bate com a develop 181afe19 em cada evidência citada (PRs ancestrais, linhas e nomes de teste), e nenhuma mitigação foi afrouxada: as linhas trocadas só ganharam o marcador de estado.
