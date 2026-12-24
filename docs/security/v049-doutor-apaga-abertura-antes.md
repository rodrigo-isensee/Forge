---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-doutor-apaga-abertura-antes
commit: 04a75405862376cdca42c15fe19f96a5d1022d48
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (PR 1708, registro `abertura` anulado antes da trava)

Etapa E1.3729, 1ª rodada, base 5b9de9bec. No domínio, só `hooks/doutor.py` (`gravar_abertura` e `anular_abertura`). Lidos também: `gravar_json`, `trava` e `run` em `hooks/_comum.py`, o leitor `prova_de_sessao_em_curso` em `bin/forge-check`, os testes e os três arquivos de mutantes.

CI do head (run 51527184424): suíte, instalação e mutação das três specs verdes; só `bateria (espera parecer)` está pendente. Rodados aqui: `RegistroDeAbertura` e `AberturaPeloHook` (22 testes, OK).

Respostas ao brief:
- **O achado A2 da segurança no PR 1640 fecha?** Sim. Com a trava presa ou trocada por fila, o registro da sessão anterior vira `null` antes da espera (`hooks/doutor.py:381`). A sonda com fila deixou o registro velho na base e `null` no head.
- **O registro da sessão anterior ainda pode valer em algum caminho de erro?** Pode ficar no disco em dois, os dois já presentes na base e nenhum criado por este PR: A1 e A2 abaixo. Hoje isso não dá nada a ninguém, porque o leitor ainda não tem chamador (`bin/forge-check:13800`).
- **Trocar por link ou por fila abre algo fora da pasta?** Não pelo que este PR muda. O `null` vai a um temporário criado sem seguir link e troca só o nome (`hooks/_comum.py:2584-2592`). Nas sondas, com o registro como link (trava livre e trava em fila) e como fila, o alvo de fora ficou intacto.
- **`null` pode valer como prova?** Não. O Stop o lê como ausente (`hooks/doutor.py:373`), e o leitor estrito recusa o que não é objeto (`bin/forge-check:13730`).
- **Há afrouxamento real?** Não. O registro velho deixa de valer em mais casos, nenhum leitor passou a aceitar mais, e o erro da trava segue indo ao erros.log pelo `principal`. Os dois testes mudados trocam "ausente" por `null`, com o mesmo efeito nos leitores.

## Gatilhos
Gatilhos: controles do Forge (hook `doutor`, sensível da catraca).

## Achados
- A1 (recomendado) hooks/doutor.py:399 · Se a própria pasta de estado falha ao ser resolvida, a gravação do `null` e o apagar de reserva falham juntos e em silêncio, e o registro velho fica. Reproduzido no head e na base. Tornar essa resolução tolerante à falha acessória, com teste.
- A2 (recomendado) hooks/doutor.py:443 · não explorável: erro em `caminhos_na_sessao` sobe antes de `gravar_abertura`, e o registro velho fica. Reproduzido no head e na base; o arquivo envolvido é do harness. Anular o registro antes dessa chamada, com teste.

## Sondas

## Detalhe dos achados
**A1.** Evidência: `hooks/doutor.py:398-402`, em que os dois ramos dependem de `hook.run()`, e `hooks/_comum.py:2749-2766`. Severidade: baixa; preexistente e sem leitor ativo. Precisa estar corrigido antes de o leitor ganhar chamador. Correção mínima: em `run()`, a falha ao criar o arquivo acessório da pasta não impede devolver a pasta, e a criação dele não segue link. Teste: SessionStart com essa falha, conferindo `null` no registro. Esforço: P. Dono: o autor do PR 1708.

**A2.** Evidência: `hooks/doutor.py:443`, fora de `try`, antes da anulação em `:449`. Severidade: informativa; é robustez, sem quem a provoque de dentro do sandbox. Correção mínima: chamar `anular_abertura` como primeiro passo do SessionStart. Esforço: P. Dono: o autor do PR 1708.

Limite que o PR declara: um Stop de outra sessão, já entre a leitura e a gravação, pode regravar o registro depois da anulação. A janela é curta, a releitura em `hooks/doutor.py:417` a estreita, e a sessão nova regrava ou anula quando obtém a trava. Não vira achado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, os testes acima e nove sondas locais do SessionStart em projeto descartável, no head e na base. O varredor de segredos, o de dependências e o SAST não estão no PATH desta estação: lacuna registrada. O diff não traz credencial, dado pessoal nem dependência.
