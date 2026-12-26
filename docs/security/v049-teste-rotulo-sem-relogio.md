---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-rotulo-sem-relogio
commit: 44ec6c5d45cc12366951997a53eb6bd56410bfaf
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049, teste da parada pelo rótulo sem relógio (E1.3692, PR 1703)

Aprovado, sem achados. **Afrouxamento real: não.** A perda declarada no corpo do PR não abre portão de merge.

## Gatilhos
Gatilhos: nenhum

O diff tem três arquivos: o fragmento do changelog, a spec de mutação nova e `tests/test_fechar_espera_rotulo_para.py`. `bin/forge-fechar`, `hooks/`, `.github/`, `docs/regras/`, `tests/config.json` e `tests/catraca.py` não mudam. O parecer existe porque o teste cobre um portão de merge.

## Achados

## Sondas

## Detalhe dos achados
**A perda declarada abre algum portão de merge? Não.** O que deixa de ser detectado é uma parada que dorme o prazo sem reler os checks e só depois sai com o código 6.
- As duas paradas (`bin/forge-fechar:2947` no passo 4 e `:1389` no P6) chamam `esperando_rotulo` (`:737`), que só escreve a mensagem e termina em `exit 6` (`:740`). Um atraso antes dessa saída gasta tempo e não leva ao merge: o efeito é de disponibilidade, não de autorização.
- O limite de 5 s media só a duração. Ele não conferia rótulo, estado dos checks nem ausência de merge.
- O merge segue preso ao head conferido (`mesclar_direto`, `:1401`), em código que o PR não toca.

**O que o teste segue conferindo nas duas paradas:** o código 6, a linha `esperando rótulo <head>`, nenhum `gh pr merge` antes do rótulo e a retomada que mescla só depois dele. Os casos negativos seguem com as mesmas asserções: rótulo já no PR, conferência rodando e catraca ausente sem o pedido do rótulo. A troca acrescenta a exigência de exatamente uma leitura dos checks até a saída.

**Provas no head revisado:**
- CI: a rodada 51507138049 terminou em sucesso no head `44ec6c5d`, com as 10 partes da suíte verdes; `catraca` verde sem rótulo no PR. Só o estado `bateria (espera parecer)` está pendente, à espera dos pareceres.
- Mutação no CI: os quatro mutantes declarados morreram, dois em `bin/forge-fechar:2947` e dois em `:1389` (sem a parada, e com a parada só depois do prazo).
- Local: o módulo alterado, 6 testes, todos verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática do diff e das duas paradas, logs do CI e o módulo de teste alterado. A suíte e a mutação completas não foram rodadas localmente; varredura de segredos local não foi rodada.
