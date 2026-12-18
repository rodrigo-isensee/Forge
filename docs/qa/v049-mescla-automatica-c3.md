---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c3
commit: 3bece30f28e49284e6676ef7c22849b6c97119c8
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-19
---
# QA: v049-mescla-automatica-c3 (E1.2759, PR 1586, revalidação da volta 3)

afrouxamento real: não (a volta só aperta o `--disparo`: o parecer passa a ser escolhido e lido pelo `documentos` e `ler_frontmatter` do `forge-check`; nada sai, e sem a opção nada muda).

Revalidação só do delta de `91fb3d84ee0e7373cc253e63680f98ad0b0f6adb` a `3bece30f28e49284e6676ef7c22849b6c97119c8` (`forge-check parecer delta`: `bin/forge-fechar`, os dois JSON de mutantes e `tests/test_fechar_automatico.py`). Os pontos A1 (review) e A3/A4 (segurança) da volta 2 estão fechados: só a raiz da pasta, sem README nem `_*`, CRLF e brancos como o `forge-check`, texto lido uma vez, os dois `die` da releitura saíram. Resta um achado: o filtro usa `ler_frontmatter` e não ignora `contrato: 0` como o `forge-check pr` (A1 abaixo, o A5 da segurança, confirmado na leitura de `bin/forge-check:313`).

- ci: 3bece30f28e49284e6676ef7c22849b6c97119c8 verde

## Achados
- A1 (bloqueante) bin/forge-fechar:2648 · o filtro do `--disparo` não ignora `contrato: 0` (o `validar_documento` do forge-check devolve None; aqui só `ler_frontmatter`): um aprovado `contrato: 0` mais novo vence o vigente com aceite do dono ou riscos-aceitos e mescla; nenhum teste nem mutante cobre `contrato`.

## Critério → teste → resultado
| Critério (RB5 / CA8, CA9, volta 3) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Só a raiz da pasta vale (subpasta, `bugs/`, `ameacas/`) | `test_aprovado_mais_novo_em_subpasta_nao_vence_o_riscos_aceitos_vigente`, `test_aprovado_mais_novo_em_bugs_ou_ameacas_nao_vence_o_qa_com_aceite_do_dono` | subpasta, pasta irmã | passa |
| README e `_*` não valem | `test_modelo_e_readme_da_pasta_nao_valem_como_parecer` (M25) | `_modelo.md`, `README.md` | passa |
| CRLF e brancos como o forge-check (A4) | `test_vigente_com_crlf_e_aceite_do_dono_nao_cai_no_aprovado_antigo`, `test_vigente_com_fecho_de_espaco_no_fim_e_aceite_do_dono_nao_cai_no_aprovado_antigo` | fim de linha CRLF, `---` com espaço | passa |
| Escolha por branch, pedido, o mais novo, sem frontmatter, aceite, bug médio ou baixo (CA8, CA9) | os testes da volta 2, inalterados | ver parecer anterior | passa |
| Parecer `contrato: 0` não vale (como o forge-check pr) | nenhum | contrato 0 | sem teste: A1 |

## Evidência
- Módulo à mão no head: `python3 -m unittest tests.test_fechar_automatico`: 61 testes, OK. `shellcheck bin/forge-fechar`: sem aviso.
- Mutantes (`bin/forge-mutante tests/mutantes/v049-mescla-automatica-c3.json tests/mutantes/v049-mescla-automatica-c3-2.json --processos 3`, rev=3bece30f28e4): 23 mutantes, todos `morreu`, nenhum sobrevivente (M1 a M17, M19 a M23 e M25; M18 e M24 já retirados). M25 novo (README e `_*` em subpasta) morreu em `bin/forge-fechar:2646`; M24 removido (o `campo_fm` deixou de existir). Cada guarda mudada na volta (documentos, branch, pedido, o mais novo, semfm, repetida, head) tem mutante; a guarda de `contrato` não existe no código, por isso o A1.
- Vermelho antes do verde: `bin/forge-testes --vermelho 91fb3d84ee0e7373cc253e63680f98ad0b0f6adb --modulos test_fechar_automatico`, saída 0: `contagem: não prova (passa na base)=56; prova (asserção)=5`; os cinco testes da volta 3 aparecem `H=ok · B=falha · prova (asserção)` (por exemplo `test_vigente_com_crlf_e_aceite_do_dono_nao_cai_no_aprovado_antigo`).
- CI: check-runs do sha 3bece30f completos e verdes (suíte 1/10 a 10/10, instalação, mutação das duas specs, teto de pulados, catraca (conferência), bateria (passos, pareceres, python 3.14, verificações longas)); o head do PR avançou depois só com pareceres (docs/reviews/ e docs/security/).
- Janela de carga: não aplicável (não é teste de velocidade nem E2E).
