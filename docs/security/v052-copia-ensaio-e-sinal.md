---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-ensaio-e-sinal
commit: f1175a36af7978a15c3481f1f3a2c44d0799045b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052

PR 1993, etapa E900.1037, só com o ensaio da limpeza. Li o diff inteiro contra a develop e o delta desde o parecer anterior. O ensaio não grava na cópia, só apaga a pasta que ele mesmo criou e não solta cópia nenhuma.

- ci: f1175a36af7978a15c3481f1f3a2c44d0799045b verde
- afrouxamento real: não. A rodada que apaga não usa o desvio e confere tudo de novo; a busca do PR grava menos do que antes; a lista permitida da config segue igual e vem antes da busca.

## Achados
- A1 (recomendado) bin/forge-copia:1793 · o alternates do ensaio faz a busca do PR consultar uma chave de config que, na cópia sem alternates, a develop não consulta. A lista permitida a barra antes; falta fixá-la também na linha de comando, no BLINDADO, como já faz bin/forge_pareceres.py:30
- A2 (recomendado) bin/forge-copia:1794 · não explorável: com a pasta de objetos da cópia sem permissão de escrita, o ensaio diz que ela sairia e a rodada real a segura (reproduzido; na develop os dois seguram). Nada se apaga. Basta dizer o limite na ajuda
- A3 (recomendado) bin/forge-copia:1798 · não explorável: TMPDIR com dois-pontos no caminho parte o PATH do ensaio, e a branch sem PR aparece como fica quando a rodada real a tira (reproduzido). Erra para o lado seguro. Basta dizer o limite na ajuda

## Sondas

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; parecer pedido pelo brief.

## Detalhe dos achados
**Anteriores.** A1 e A2 fechados: o código da parada saiu inteiro (`bin/forge-copia`, delta desde 7e47f17f1). Não resta busca de processos, prazo, adoção de órfãos nem envio de sinal a outro processo. O único tratador novo é o do ensaio, que apaga a pasta dele e encerra a própria ferramenta.

**A1.** Severidade baixa. Defesa em profundidade: não dá alcance novo a quem já escreve na config da cópia, e a cópia que nasce com base de objetos já consulta a chave na develop (conferido). Correção mínima: a mesma opção de `bin/forge_pareceres.py:30` no `BLINDADO` (`bin/forge-copia:207`), com um teste. Conferi a correção numa cópia do programa: fecha o caso nos dois tipos de cópia, e a cópia normal segue saindo. Esforço P. Dono: o autor do PR.

**A2 e A3.** Severidade informativa, sem caminho de ataque: ninguém ganha nada, e a rodada real decide sozinha. Esforço P. Dono: o autor do PR.

**Conferido sem achado:**
- **Pasta temporária** (`bin/forge-copia:1781`): nome aleatório de 64 bits, criação exclusiva, modo 700. Só o próprio usuário ou o administrador a troca. A remoção não segue link e mira só esse nome.
- **`git` do ensaio** (`bin/forge-copia:1795`): fica nessa pasta, com os caminhos citados para o shell, e devolve o PATH original antes de abrir o verdadeiro. O PATH trocado só vale na chamada do `forge-check vazio`; na rodada real o prefixo é vazio. Se ele não rodar, a cópia fica.
- **Config da cópia:** sete chaves fora da lista, postas antes do ensaio, seguram a cópia sem rodar nada. Posta durante a consulta ao PR, a chave também a segura.
- **Config do usuário** que faz a busca gravar mais (índice de commits, poda de refs e etiquetas, limpeza automática): a cópia fica igual, arquivos e refs.
- **Base de objetos própria da cópia**, por caminho relativo: o ensaio a lê, e o veredito dele é o da develop.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Feito: leitura do diff, `tests/test_copia_ensaio_e_sinal.py` (14 testes, verde) e sondas em cópias, remoto e `gh` fictícios, na develop e no head. A suíte e a mutação são as do CI. Nenhuma varredura de segredo ou de dependência foi rodada à mão; o diff não traz dependência.
