---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-git-objetos-vazios
commit: 87283f6ad9fbd2d304aa1f65267b76e37408edb2
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048-git-objetos-vazios (E14.1118, PR 1108)

- ci: 87283f6ad9fbd2d304aa1f65267b76e37408edb2 verde

`gh pr checks 1108` no head: todos os checks concluídos e verdes fora `bateria (pareceres)`, `bateria` e `catraca` (esperam parecer e rótulo; o `catraca` em falha é o exigido que aguarda o parecer/rótulo, e o merge exige todos). Suíte inteira não rerrodada; local, só os módulos afetados e os mutantes.

## Achados
- A1 (bloqueante) tests/mutantes/v0434-integracao-2.json:161 · Q32 realinhado sobrevive: com o mutante aplicado, `tests.test_doutor` (único módulo declarado) passa; quem mata a linha bin/forge-doutor:594 é `test_doutor_objetos_vazios` (OV-M9). Declare esse módulo em `testes` do Q32.

## Critério → teste → resultado
Sem especificação de UX; as obrigações vêm do pedido (GIT-OBJETOS-VAZIOS-APOS-REINICIO).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Agente segue barrado ao apagar objeto do `.git` (abuso), com a recusa apontando `forge doutor` | `AgenteBarrado.test_apagar_objeto_vazio_segue_barrado_e_aponta_o_doutor` (find -delete e rm, papéis tech-lead e jarvis; objeto continua existindo) | permissão: agente | passou (exit 2, objeto intacto) |
| Outra pasta do `.git` não aponta o doutor (controle negativo) | `test_outra_pasta_do_git_nao_aponta_o_doutor` | `.git/HEAD` fora de `objects/` | passou (passa também na base: controle, não prova) |
| Dentro do Claude só avisa, sem conserto | `Doutor.test_dentro_do_claude_so_avisa_sem_conserto` | permissão: dentro/fora do Claude | passou |
| Fora do Claude, pergunta própria; apaga só o objeto solto de 0 byte (não o cheio, não o alheio, não o do pack) | `test_fora_do_claude_o_conserto_pede_o_s_proprio_e_apaga_so_o_objeto_vazio` | nome fora de 38/62 hex, pack, tamanho > 0 | passou |
| Sem "s" (n, vazio, "sim, mas não") nada se apaga; com "s" apaga | `test_no_terminal_sem_o_s_do_dono_nada_se_apaga`, `test_no_terminal_com_o_s_do_dono_apaga` | resposta vazia/ambígua | passou |
| Objeto que ganhou conteúdo depois da lista fica | `test_objeto_que_ganhou_conteudo_depois_da_lista_fica` | corrida lista/apaga | passou |
| git que falha não lista; sem vazio, silêncio; aviso no diagnóstico rápido do hook | `test_git_que_falha_nao_lista_nada`, `test_sem_objeto_vazio_silencio`, `test_diagnostico_rapido_do_hook_avisa` | git sem resposta, vazio | passou |

Execução local no head (cópia `/workspaces/.forge-contrib/wt/v048-git-objetos-vazios-qa-engineer`): `python3 -m unittest tests.test_doutor_objetos_vazios` 10 testes OK; `tests.test_testes_tocados` 213 testes OK (1 pulado, preexistente); `tests.test_doutor` com o Q32 aplicado, 128 testes OK (ver A1).

## Vermelho antes do verde
```
vermelho: base=df18e74d4170 head=87283f6ad9fb módulos=test_doutor_objetos_vazios (restrito por --modulos)
revertidos à base: bin/forge-doutor, bin/forge-testes, changelog.d/v048-git-objetos-vazios.md, hooks/conformidade.py
AgenteBarrado.test_apagar_objeto_vazio_segue_barrado_e_aponta_o_doutor · H=ok · B=falha · prova (asserção)
AgenteBarrado.test_outra_pasta_do_git_nao_aponta_o_doutor · H=ok · B=ok · não prova (passa na base)
Doutor.* (8 testes) · H=ok · B=erro · prova (API ausente)
contagem: não prova (passa na base)=1; prova (API ausente)=8; prova (asserção)=1
```
O único que não prova é o controle negativo, declarado como tal.

## Mutantes (`bin/forge-mutante tests/mutantes/v048-git-objetos-vazios.json tests/mutantes/v048-git-objetos-vazios-2.json`)
```
forge-mutante: pedido=v048 rev=87283f6ad9fb spec=605a47a3... spec=feaecd5d...
OV-M1 · morreu · hooks/conformidade.py:1915
OV-M2 · morreu · bin/forge-doutor:309
OV-M3 · morreu · bin/forge-doutor:316
OV-M8 · morreu · bin/forge-doutor:314
OV-M4 · morreu · bin/forge-doutor:318
OV-M5 · morreu · bin/forge-doutor:328
OV-M6 · morreu · bin/forge-doutor:340
OV-M7 · morreu · bin/forge-doutor:344
OV-M9 · morreu · bin/forge-doutor:594
```
9 de 9 mortos. `--cobertura --base df18e74d...`: todas as linhas de guarda mudadas (309, 314, 316, 328, 340, 344, 594, conformidade 1915) com mutante declarado; nenhuma sem.

Q32 de `v0434-integracao-2.json` (realinhado), rodado numa spec temporária de 3 mutantes (Q30, Q31, Q32) commitada só na minha cópia e descartada:
```
forge-mutante: pedido=v0434-integracao rev=54ec4dd7985a spec=2b4d639b...
Q30 · morreu · bin/forge-doutor:586
Q31 · morreu · bin/forge-doutor:589
Q32 · sobreviveu · bin/forge-doutor:594
```
A rodada inteira dessa spec (16 mutantes) estourou o prazo de 560 s neste ambiente, por isso só esses três. Q32 sobrevive: ver A1.

## Notas
- `forge-check proximo --etapa E14.1118` recusou a etapa de 4 dígitos (defeito conhecido, não bloqueia).
