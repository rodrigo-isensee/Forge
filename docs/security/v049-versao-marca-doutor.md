---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-marca-doutor
commit: 42b332d4940667d2960f6d6b1151ebb4a1ab0850
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (PR 1656, PR-1b2, `patch_sem_guarda` no cache do doutor)

Etapa E1.3329, 1.ª rodada. Um achado bloqueia: a `ultima` gravada e a marca vêm de duas consultas, e o registro pode dizer `true` para uma versão sem marca. O requisito V1.1d (c) proíbe isso. O impacto hoje é nenhum, porque ninguém lê o campo; ele passa a valer no PR-1e. Herança, endereço e custo estão corretos.

CI do head conferido: tudo verde, exceto `bateria (espera parecer)`. Rodei aqui os 11 testes `patch_sem_guarda` (verdes) e sondas próprias.

## Gatilhos
Gatilhos: controles do Forge (`hooks/doutor.py`), parse de entrada da rede (`ls-remote`)

## Mitigações do modelo de ameaças (`docs/security/ameacas/v049-versao-patch-v2.md`)
- V1.1b, V1.1c e V1.1e: cumpridas até o cache. O campo sai do resultado da função (`hooks/doutor.py:98-107` e `:150`), com teste em `test_patch_sem_guarda_false_sem_marca_valida_em_todo_o_intervalo`.
- V1.1d: (a) e (b) cumpridas no mesmo teste; **(c) não cumprida** (A1).
- V1.1f: cumprida na gravação (detalhe em "Herança"). A parte da leitura é do PR-1e1.

## Achados
- A1 (bloqueante) hooks/doutor.py:132 · V1.1d (c): `ultima` e marca vêm de dois `ls-remote`; se a tag sem marca só aparece no 1.º, o registro guarda `ultima` 0.50.3 com `patch_sem_guarda: true` (S1). Correção: passar `resultado["ultima"]` e dar false se a `ultima` da 2.ª consulta for outra

## Sondas
- S1 · 1.ª saída: v0.50.1 e v0.50.2 com marca, v0.50.3 sem; 2.ª saída: a mesma sem a v0.50.3; atual 0.50.0 · espera: ultima 0.50.3 com patch_sem_guarda false · obtido: ultima 0.50.3 com patch_sem_guarda true

## Detalhe dos achados
**A1.** Evidência: `hooks/doutor.py:131-132` e `:150`; `bin/forge_versoes.py` calcula a sua própria `ultima` em `patch_sem_guarda` e não a devolve nem a compara. O PR declara o caso como risco residual, mas ele contraria o modelo de ameaças ("`ultima` e marcas saem da mesma saída") e a seção 4 do desenho. Risco aceito é do dono, não do PR.
- Caminho: quem tem escrita no remoto apaga a tag entre as duas consultas, ou as duas consultas recebem respostas diferentes do servidor (hipótese, não reproduzida). Quando o PR-1e ler o campo, uma versão de guarda seria tolerada na sessão em curso até a consulta do dia seguinte.
- Severidade: baixa. A janela é de até 3 s, uma vez por dia, e quem tem escrita também pode criar a marca à mão (V1.1h, com o dono). Bloqueia por ser requisito escrito e defeito provado em `hooks/`, não pela gravidade.
- Correção mínima (proposta, não executada): `patch_sem_guarda` ganha um parâmetro opcional com a `ultima` esperada e devolve `(False, None)` se a `_maior_tag` da sua saída for diferente; o doutor passa `resultado["ultima"]`. Mais o teste da S1 e o mutante que tira a comparação. Isso toca `bin/forge_versoes.py`, que o PR deixou fora do corte.
- Esforço P. Dono: tech-lead (autor do PR).

**Herança (V1.1f), sem achado.** Conferi cada gravação de `versao-nova` em `hooks/doutor.py`:
- `:123` (marca `avisado`): só regrava registro do próprio dia, e o campo é o daquela consulta.
- `:138` (`falhou_em`): escreve `false` por cima. Sonda: cache de ontem com `true` e consulta que falha dão `false`.
- `:148-155` (registro novo): não parte do antigo; com a consulta desligada, só `defasado` e `ultima` passam, e o campo fica `false`.
- `:172`, `:184` e `:189` (relógio): preservam o campo e a `data` do registro relido. Se ele for de outro dia, segue com a data antiga; o leitor do PR-1e1 tem de exigir a data do dia.

**Endereço, sem achado.** As duas consultas usam `url_do_forge()` no mesmo processo, com a mesma validação. Endereço inválido ou consulta desligada dá `desligada`, sem segunda consulta. `FORGE_REPO_URL` no ambiente desvia as duas juntas, como já desviava a da versão antes deste PR.

**Custo do segundo `ls-remote`, sem achado.** O segundo recebe o que sobra dos 3 s. Com o git real e um servidor local que não responde: limite 3 leva 3,01 s; 0,5 leva 0,5 s; 0 e -0,4 voltam na hora. Todos dão `false`, sem exceção. O teto de rede do Stop continua o de antes: 3 s da versão mais 3 s do relógio. A segunda consulta só ocorre com o plugin atrasado, em geral uma vez por dia, e fora da trava.

**Outros desencontros entre as consultas.** Tag nova sem marca só na 2.ª: `false`. Tag nova com marca só na 2.ª: `true` com a `ultima` da 1.ª, que tem marca, portanto correto. 2.ª consulta vazia ou com falha: `false`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. V1.1h continua com o dono. Ferramentas: sondas locais com a biblioteca padrão e o git real contra um servidor local mudo, os testes novos e o CI do head. As varreduras de segredo, dependência e workflow não foram rodadas: o diff não toca dependência nem workflow, e a leitura dele não achou segredo.
