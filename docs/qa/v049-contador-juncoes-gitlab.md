---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-contador-juncoes-gitlab
commit: 3dfbf42bc73b2d8513243567f80e67f28cac9db9
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 contador conta junções do GitLab, revalidação (E1.1875)

Delta testado: `d73ae2f7..3dfbf42b` (bin/forge-contador, testes e specs de mutantes). O head do PR depois de 3dfbf42b traz só commits de parecer (05b47740 segurança, 4c0bd6b4 review), sem código novo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CONTADOR-JUNCOES-GITLAB: só a junção de dois pais conta (S3) | test_commit_de_um_pai_com_o_assunto_da_juncao_nao_conta | commit comum com o assunto exato da junção | vermelho na base, verde no head |
| NUL entre commits; lixo depois de \x1c não vira junção (S2) | test_lixo_depois_do_separador_nao_vira_juncao | assunto com \x1c | vermelho na base, verde no head |
| separador no assunto não parte a junção em duas (S1) | test_separador_no_assunto_nao_parte_a_juncao_em_duas | U+2028, \r, \x1c | vermelho na base, verde no head |
| testes anteriores (4 do E1.1848) | test_conta_os_dois_formatos…, test_juncao_dentro_do_ramo…, test_nao_conta_commit_comum…, test_so_juncoes…dao_numero | marca, first-parent, âncoras | verde no head; passam também na base do delta (já provados vermelhos na base 4a108a57 pelo parecer anterior) |

## Cenários e resultado real
- Vermelho (`bin/forge-testes --vermelho d73ae2f7 --modulos test_contador_gitlab`): `vermelho: base=d73ae2f76eeb head=3dfbf42bc73b`; os 3 testes novos "H=ok · B=falha · prova (asserção)"; `contagem: não prova (passa na base)=4; prova (asserção)=3`. Os 4 que passam na base são os do parecer anterior, não novos.
- Mutantes do delta: `bin/forge-mutante tests/mutantes/v049-contador-juncoes-gitlab.json --base d73ae2f7` recusou ("máquina acima do teto: load1/nproc 1.00 no teto 0.75"; linha `base=d73ae2f76eeb… rev=3dfbf42bc73b…`; nada executado). Prova à mão, cópia sem `.git` em `$TMPDIR`, troca `de`→`para` da spec (cada `de` ocorre uma vez) e os testes da spec: M4 rc=1 (1 erro, morreu), M5 rc=1 (1 erro, morreu), M28 da spec v0480 (linha `de` atualizada) rc=1 (2 erros, morreu). Não é a saída do `forge-mutante`.
- Cobertura: as duas condições novas do diff (`len(pais.split()) >= 2` e o `split("\0")`) têm M4 e M5; a linha do `sum` segue com M1 e M28.
- Diff conferido contra os CA: o `--cleanup=verbatim` no helper de teste só preserva o assunto com separador; a docstring do contador ganhou "com dois pais", sem efeito de código.
- Contagem por severidade: crítica 0, alta 0, média 0, baixa 0.
- Suíte inteira: no CI do head (decisão do dono de 13/12), sem linha de suíte local.
- ci: 3dfbf42bc73b2d8513243567f80e67f28cac9db9 verde
