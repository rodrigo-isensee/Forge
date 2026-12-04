---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-espera-amarela
commit: ba62f476c8b125f00cc32d6bc342a0a246d9deac
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (E1.116, PR 1166, ESPERA-AMARELA, volta 1)

Gatilhos: workflow de CI em `PROTEGIDOS` (sem mudança no delta), controle do Forge `bin/forge-vigiar-ci` (veredito de CI).

- ci: ba62f476c8b125f00cc32d6bc342a0a246d9deac verde
- ci, detalhe: no CI run 47265150662, a suíte 1/10 a 10/10, passos, pareceres, verificações longas, python 3.14, instalação, teto de pulados e `bateria (suíte verde, falta parecer)` estão em success. O Catraca run 47265150701 está vermelho por dois motivos só: falta o rótulo `afrouxa-regra` do dono (os três workflows mudaram na 1.ª rodada) e há seis valores esperados trocados, que confiro abaixo.
- delta lido: `forge-check parecer delta docs/security/v049-espera-amarela.md`, intervalo 7feffe03..ba62f476, sem o que veio da develop. No domínio está `bin/forge-vigiar-ci`. Li também `tests/test_vigiar_ci.py` e `tests/mutantes/v049-espera-amarela.json`, porque a catraca manda conferir os valores trocados. Nada em `.github/` mudou.

## O vigia nunca dá verde com o exigido ausente
- `veredito()` (`bin/forge-vigiar-ci:155-185`): com um exigido ausente, há dois caminhos. Se falta a variante de espera de algum ausente, o vigia segue esperando (None, `:171-172`). Se a variante de todos os ausentes está no rollup, o fim é `fim=vermelho` (rc 1) ou `fim=espera` (rc 3, `:182`), nunca `fim=verde`. Confirmo o rc 3 nas sondas S1 a S4: verde ali seria falso, porque o merge exige `bateria`.
- `SINAIS` (`:173-174`) só faz o vigia ignorar check pendente, e o cálculo de ausentes vem antes. Se um exigido tiver nome que está em `SINAIS` e estiver pendente, sai `fim=vermelho` por `:177-178` (exigido fora de SUCCESS), não verde. Um job do PR com o nome de um status de `SINAIS` também não leva a verde: o exigido continua ausente ou continua precisando de SUCCESS.
- O vigia lê os nomes da `.github/workflows` da própria cópia instalada do Forge (`:33`), não do head do PR. Para alterá-los, é preciso já ter escrita na instalação. Não há caminho de ataque a partir do PR.

## Leitura ilegível falha fechada
- Erro de leitura ou de decodificação devolve `({}, set())` (`:45`), e o `veredito` sai com `fim=erro` e rc 2 (`:168-169`, M11). Um `espera=` duplicado não vale (`len(v) == 1`, `:46`, M10): o exigido fica sem variante, e o vigia espera em vez de dar verde.
- Leitura parcial (um workflow sem `espera=` e o outro legível): para o exigido sem variante, o vigia espera sem fim em vez de sair com erro. Como nunca dá verde, a falha é fechada e não é achado. Vai a ideias por ordem do dono (recomendado não explorável).

## Valores esperados trocados (a catraca manda conferir)
Os seis valores trocados ficam nos testes `tests/test_vigiar_ci.py:144`, `:174`, `:189`, `:198`, `:209` e `:335`. Em todos, a troca só muda o nome que aparece no `fim=espera`: sai o contexto do status e entra o nome real do job no rollup. O rc continua 3 e nenhum teste passa a aceitar rc 0. `test_agregadores_do_vigia_sao_os_dos_workflows` agora prende também `SINAIS` e fica mais forte. O filtro de `:335` exclui o job e o status de espera, como antes. Nenhum teste foi afrouxado.

## Provas executadas aqui
- `python3 -m unittest tests.test_vigiar_ci` no ba62f476: 36 testes, OK. Rodei com carga 7,53, depois de esperar ela ficar abaixo de 8.
- `forge-mutante tests/mutantes/v049-espera-amarela.json` no ba62f476: M1 a M11 morreram. M8 (`:173`) e M9 (`:170`) morreram por erro do teste. O teto de 15 s do subprocesso estoura porque, sob o mutante, o vigia segue esperando, e esse é justamente o defeito que eles simulam.

## Riscos aceitos e ferramentas
Sem risco aceito e sem achado. A ferramenta de workflow, a de auditoria de workflow e a de segredos da skill não estão no PATH (lacuna registrada). Não rodei a suíte inteira aqui (ordem do dono): vale o CI do head.
