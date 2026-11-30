---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-prepush-falha-fechada
commit: d6794da161b4f127ab70e5539c6e26490e88433a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (E14.644, PREPUSH-MODELO-FALHA-ABERTA, PR #1039)

1ª rodada. Base 89c8f592, head d6794da1. Delta: `docs/devops/prepush-falha-fechada.md` (proposta de diff para o dono), `tests/test_pre_push_trava.py:897-968` (`ModeloFalhaFechada`), duas linhas no mapa de `bin/forge-testes:256,270` e o fragmento do changelog. O gancho do modelo (`templates/projeto/.githooks/pre-push`) não muda neste PR. Não havia parecer de segurança anterior nesta branch, então não há achado anterior a revalidar.

- ci: d6794da161b4f127ab70e5539c6e26490e88433a verde

## Gatilhos
Gatilhos: guarda do envio local nos projetos (pre-push do modelo, checagem própria do projeto via `pre-push.local`).

## A proposta fecha?
Sim. A linha nova (`case "$0" in */*) hook_dir="${0%/*}" ;; *) hook_dir="." ;; esac`) tira o utilitário externo do caminho: a pasta sai de expansão do próprio bash e não depende mais do PATH. Mesma semântica do `dirname` em todos os formatos de `$0` que o git produz: caminho absoluto (`core.hooksPath` absoluto), relativo com barra (`core.hooksPath=.githooks`, o git executa `.githooks/pre-push` com a raiz como pasta atual), link de `.git/hooks/` e barra dupla (`a//pre-push` dá `a/`, que resolve igual). `$0` sem barra não sai do git (ele sempre passa o caminho com a pasta) e, se acontecer, dá `.` como o `dirname` dava; `/pre-push` dá `/pre-push.local`, o mesmo arquivo que `//pre-push.local`.

## Abre outro caminho de pular?
Não. Conferi o que vem depois da linha (`templates/projeto/.githooks/pre-push:275-314`): `so_docs` (`:62-90`) falha fechada (sem `mktemp` ou sem base clara, devolve 1 e roda tudo); sem `flock` a checagem roda sem esperar a vez (não pula); `FORGE_PREPUSH_ESPERA` e `FORGE_PREPUSH_TIMEOUT` só aceitam inteiro de 1 a 999999, sem valor que desligue; `rodar_etapa` barra saída diferente de 0. A linha nova não lê variável do ambiente, não chama comando nem cria arquivo: `hook_dir` é variável nova, sem uso anterior no gancho. O PATH hostil (quem já controla o PATH do usuário) segue fora do modelo de ameaças, como antes: quem tem isso também tem `--no-verify`. O `pre-push.local` ausente ou sem `+x` continua passando calado (`:275`), por desenho anterior e fora do delta; sem ator diferente de quem já pode pular a checagem.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Provas desta rodada, no head d6794da1:
- `python3 -m unittest tests.test_pre_push_trava.ModeloFalhaFechada -v`: 2 testes, OK, 0,74 s. O teste roda o gancho com `dirname` falso (sai 127) na frente do PATH e um `pre-push.local` que barra; os mutantes "volta ao dirname" e "pasta com barra vira vazia" trazem a falha aberta de volta.
- Sonda própria, envio de verdade (`git push` para um repositório bare descartável, HOME temporário), gancho corrigido pelo diff da proposta contra o modelo atual, `core.hooksPath` relativo e absoluto, com e sem `dirname`: corrigido sai 1 com `local-rodou` nos quatro casos; o modelo atual sai 0 e envia (`f -> f`) sem `dirname` nos dois formatos de `hooksPath`, e barra com `dirname`. Defeito reproduzido e conserto confirmado também no caminho relativo, que o teste (caminho absoluto) não exercita.
- Shellcheck do gancho corrigido: nenhum aviso, como o atual.
- O teste aplica só o bloco `diff` da proposta numa cópia em pasta temporária (`git apply` com `cwd` nela) e roda o gancho num repositório descartável; sem entrada externa nem escrita fora do temporário.
- Suíte inteira só no CI: runs 46329688244 e 46329688138 no head d6794da1, conclusão success (cinco partes, instalação, catraca, pareceres, teto de pulados).

## Riscos aceitos e ferramentas
Sem risco aceito. O defeito continua nos projetos até o dono aplicar o diff (o arquivo é da pasta de ganchos). Ferramentas: leitura estática do delta e do gancho, shellcheck e a sonda de envio local. Lacuna: o varredor de segredos não está no PATH desta estação (o delta não tem credencial, conferido a olho); o CI cobre a varredura.
