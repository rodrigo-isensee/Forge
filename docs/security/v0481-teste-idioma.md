---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v0481-teste-idioma
commit: 1d8ab18625f91b5d44c6b913686cc4d20ff6c2d6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (teste da trava do pre-push com idioma fixo, PR 1069)

Etapa E14.815, 1ª rodada. Diff revisado: `f5c014d9..1d8ab186` (tests/test_pre_push_trava.py, changelog.d/v0481-teste-idioma.md).

ci: `gh pr checks 1069` no head 1d8ab186: suíte 1/5 a 5/5, bateria, catraca, instalação e teto de pulados em pass; só `bateria (espera parecer)` pendente, à espera dos pareceres.

## Gatilhos
Gatilhos: teste de guarda do Forge (`R-SEGURANCA`): o teste da trava do hook pre-push (controle que barra envio direto às branches protegidas); o hook não muda.

## Achados

## Sondas

## Detalhe dos achados
Verificado sem achado:
- A mudança fixa `LANG` e `LC_ALL` em `C.UTF-8` só no ambiente dos processos que o teste lança (tests/test_pre_push_trava.py:28); o hook (.githooks/pre-push) não muda, então nenhum caminho de envio real ganha ou perde comportamento.
- Fixar o idioma no teste não esconde ramo do controle que dependa do idioma: os trechos do hook sensíveis a idioma já fixam `LC_ALL=C` ou `LC_COLLATE=C` por conta própria (.githooks/pre-push:60, :77, :229, :366, :383, :512), logo o resultado das guardas é o mesmo sob qualquer idioma da máquina.
- O filtro do aviso de idioma continua provado à parte, sem depender do ambiente: classe `AvisoDeLocale` (tests/test_pre_push_trava.py:87-100), incluindo a linha do hook que imita o aviso e não pode ser apagada.
- O envio direto às branches protegidas segue coberto (`test_envio_direto_continua_barrado_com_trava_e_com_status`, tests/test_pre_push_trava.py:285), agora sem ruído do ambiente na saída de erro.
- O ambiente continua tirando `GIT_*` e `FORGE_SUITE_*` antes de somar o idioma (tests/test_pre_push_trava.py:24); nada do ambiente de quem roda vaza para o repositório de brinquedo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do diff; `python3 -m unittest tests.test_pre_push_trava` no clone (55 testes, OK, 4 pulados). Suíte inteira: CI do PR 1069 verde no head revisado. Varredura de segredos e SAST não se aplicam (só teste e fragmento de changelog; nenhum workflow mudou).
