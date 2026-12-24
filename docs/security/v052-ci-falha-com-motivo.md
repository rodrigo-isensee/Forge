---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-ci-falha-com-motivo
commit: 64f4efe2337257411d31980cda96e7f256219500
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v052, motivo da falha do CI em anotação (E900.79, PR 1734, 2.ª rodada)

**Há afrouxamento real: não.** Nenhuma regra, permissão, gatilho ou condição de reprovação muda; o passo novo só informa, e um passo vermelho nunca sai anotado só como espera.

Gatilhos: CI/CD (`.github/`).

- ci: 64f4efe2337257411d31980cda96e7f256219500 verde

## Achados

## Sondas

## Achados da rodada anterior
- A1 (limpar antes de cortar): **fechado.** `scripts/anotar-motivo.py:73` limpa a linha inteira e só depois corta; `test_a_decima_limpa_antes_de_cortar` prova.
- A2 (forma inteira da mensagem de espera): **fechado.** `scripts/anotar-motivo.py:20` casa a linha inteira, e a de arquivo protegido é reconhecida pela função da própria catraca (`:40`); `test_trecho_parecido_nao_vira_espera_do_rotulo` prova.

## Delta lido
De 1cd5be28e a 64f4efe23: em código, só `.github/workflows/catraca.yml` e `scripts/anotar-motivo.py`; o resto são testes, specs de mutação e pareceres.
- **Texto livre na anotação.** Sem linha de motivo, vão as últimas 8 linhas do registro, cada uma limpa e cortada em 240, e o conjunto em 2000. Quinze entradas hostis em cada modo, em brinquedo (quebra de linha, CR, `%0A`, `::`, separadores Unicode, terminal, texto bidirecional, bytes inválidos, comando na forma antiga, linha de 3 MB): nenhuma saída fora da forma `::error|warning title=...::...`, nenhum `::` nem controle no texto.
- **Segredo.** Valores falsos no fim da linha, em cima dos cortes de 150, 240 e 600 e na forma de atribuição saíram redigidos. A redação cobre classes conhecidas, não toda credencial; os jobs só têm o token de leitura do run, e o passo de anotação não o recebe por variável. O registro bruto já era público.
- **De onde vem o código carregado.** Na catraca, o anotador, o módulo de limpeza e a catraca que ele carrega vêm todos de `$RUNNER_TEMP/base`, a base do PR, também em PR de terceiro (`.github/workflows/catraca.yml:91`). Com módulos de mesmo nome plantados na pasta do PR, nenhum rodou. Na mutação ele vem do PR, num job que já rodava código do PR, sem acesso novo.
- **Falha ao carregar a catraca.** Vira erro em vez de espera (`test_sem_a_catraca_ao_lado_a_protegida_sai_como_erro`): o lado seguro.
- **Resultado do passo.** O `outcome` entra por `env:` e só decide se há erro a anotar. O rc segue o da ferramenta, com ou sem registro gravável (`test_guardar_o_registro_nao_muda_o_resultado`); teste vermelho não deixa o passo verde.
- **A catraca usa o script da base: sim**, sem mudança nesta rodada.
- **Volume.** 10 mil violações levam 5 s e 30 mil, 56 s; saem no máximo 10 anotações por nível. O teto de tempo do job reprova, nunca aprova.
- **Testes do diff.** 23 testes, `OK`; as cinco specs de mutação e a suíte estão verdes no CI.

## Limites
- Neste PR, o passo de anotação da catraca sai pelo ramo "base anterior ao anotador"; só roda de verdade depois que o anotador estiver na base.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do delta, dos workflows, da catraca e do módulo de limpeza; os testes do diff; sondas em pasta de brinquedo com valores falsos; o CI (runs 51647411559 e 51647411618). Os varredores de workflow e de segredos não estão no PATH desta estação: lacuna registrada.
