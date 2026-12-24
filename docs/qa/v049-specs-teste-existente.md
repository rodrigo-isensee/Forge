---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-specs-teste-existente
commit: d426e182f4d5a529b61855f0aeaf857c779006e0
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049, specs de mutante com teste que existe (E1.3641, E1.3649, parecer E1.3753, PR 1709)

- ci: d426e182f4d5a529b61855f0aeaf857c779006e0 verde

Check-runs do próprio sha lidos pela API: 10 partes da suíte, as duas pernas de mutação das specs do diff, catraca e teto de pulados em success; os pulados são os jobs de push na develop e a cobertura informativa.

Afrouxamento real: **não**. Nenhuma regra, trava ou teste muda para aceitar mais. Fora das specs e do teste novo, o diff só acrescenta o módulo novo à lista de `bin/forge-testes` (roda mais teste) e o fragmento de changelog. As guardas mutadas (`de` e `para`) são as mesmas; só o teste citado muda.

## Critério → teste → resultado
Critérios tirados do brief e do escopo das etapas E1.3641 e E1.3649 (correção sem especificação nova).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 nenhuma spec cita teste inexistente | conferência por `ast` de todas as specs, base e head | os cinco mutantes citados | base: 5 referências sem teste; head: 0 |
| CA-2 cada mutante das duas specs morre pelo teste certo | jobs de mutação do CI e aplicação à mão numa cópia | cinco trocas de teste citado | passou |
| CA-3 a base lida pelo hook no `git merge` (`hooks/parecer.py:937`) | `test_git_merge_depois_do_merge_puro_da_base_libera` | merge puro da base libera; mudança do autor bloqueia | sobrevive aos testes da base, morre com o novo |
| CA-4 base fora de develop, homolog e main (`bin/forge-check:1645`) | `test_base_fora_do_fluxo_recusa_pelo_arquivo_que_a_base_trouxe` | base fora do fluxo | sobrevive aos testes da base, morre com o novo |

## Cenários e resultado real

### Mutação no CI deste head
Os jobs rodaram `forge-mutante <spec> --base HEAD^1`. Todas as guardas das duas specs saíram `morreu`: as quatro de `tests/mutantes/k164-mesma-base.json` (`hooks/parecer.py:937` e `:915`, `bin/forge-check:1654` e `:1645`) e as treze de `tests/mutantes/v0479-sandbox-controle.json`, sem sobrevivente nem `sem veredito`. O log do CI não diz o motivo da queda; o motivo foi conferido à mão, abaixo.

### Motivo da queda, aplicado à mão numa cópia do head
Controle verde e falha com a troca aplicada:

| Guarda | Falha observada |
|---|---|
| `hooks/parecer.py:937`, chamada sem a base | código 2 em vez de 0: `src/outro.js mudou depois do parecer`, arquivo que só a base mudou |
| `hooks/parecer.py:915`, base nunca lida | pronto com parecer aprovado recusado, código 2 em vez de 0 |
| `bin/forge-check:1654`, base resolvida descartada | veredito 1 em vez de 0: `src/y.txt mudou depois do parecer` |
| `bin/forge-check:1645`, base fora do fluxo aceita | a recusa passa a ser só a falta do resultado gravado, sem `src/outro.js` |
| `templates/projeto/.claude/settings.json:41`, caminho a mais no `deny` | `.forge/run/pesado.fila` presente na lista |

### As duas guardas novas sobreviviam
O teste que a spec da base citava (`test_hooks.Hooks.test_fixtures`) não existe mais, foi dividido em fatias. Rodei, na cópia da base, os 588 fixtures do hook `parecer` (19 com `base` no nome) pelo mesmo executor das fatias:

- controle: OK (128,6 s);
- chamada sem a base (`hooks/parecer.py:937`): OK (121,0 s), sobreviveu;
- base fora do fluxo aceita (`bin/forge-check:1645`): OK (139,8 s), sobreviveu.

As quatro fatias inteiras, com os fixtures de todos os hooks, passaram de 500 s na máquina carregada e não terminaram; a prova à mão vale para o recorte do hook `parecer`, o hook que essas duas guardas servem; os fixtures dos outros hooks ficam fora dela.

### Vermelho antes do verde
O pedido não muda código de produção, então o teste novo passa na base por desenho. A prova dele é a mutação acima.

```
vermelho: base=01d6f5b935f3 head=21cbca4b0c52 módulos=test_k164_mesma_base (restrito por --modulos)
test_base_fora_do_fluxo_recusa_pelo_arquivo_que_a_base_trouxe · H=ok · B=ok · não prova (passa na base)
test_git_merge_depois_do_merge_puro_da_base_libera · H=ok · B=ok · não prova (passa na base)
```

### Outras checagens
- `python3 -m unittest tests.test_k164_mesma_base`: 2 testes, OK (7,2 s).
- `bin/forge-mutante --cobertura --base 01d6f5b9`: só `spec editada` para as duas specs, sem linha não coberta.
- `forge-testes --listar hooks/parecer.py` e `bin/forge-check` incluem o módulo novo.
- `forge-mutante` local: três tentativas recusadas pelo semáforo (`load1/nproc` acima do teto 0.75), nada executado; vale a rodada do CI.
