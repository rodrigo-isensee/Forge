---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-doutor-apaga-abertura-antes
commit: db32d9a0252f062da345144c63d5121006a02dbc
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (PR 1708, registro `abertura` anulado antes da trava)

Etapa E1.3760, revalidação. Delta lido: de 04a754058 a db32d9a02. No domínio, só `hooks/doutor.py` (`anular_abertura` e `principal`). Lidos também: `run`, `copia_principal` e `gravar_json` em `hooks/_comum.py`, o leitor em `bin/forge-check`, os testes e os quatro arquivos de mutantes do delta.

CI do head (run 51542033269): suíte, instalação e mutação das quatro specs verdes; só `bateria (espera parecer)` está pendente. Rodados aqui: `RegistroDeAbertura`, `AberturaPeloHook` e os testes da sessão em curso (58 testes, OK).

Achados da rodada anterior:
- **A1: fechado.** Se `run()` falha, o registro é anulado pelo caminho direto da pasta (`hooks/doutor.py:398-407`). Sondas com dois erros diferentes, e a partir de uma worktree: registro velho no código anterior, `null` no head.
- **A2: fechado.** A anulação é o primeiro passo do SessionStart (`hooks/doutor.py:448`). Mesma sonda: registro velho no código anterior, `null` no head.

Perguntas do brief:
- **O caminho direto segue link?** No registro, não: com `abertura` como link ou como fila, só o nome foi trocado e o alvo ficou intacto. Na pasta, sim: `.forge/run` que é link é seguida, como já faz o caminho normal.
- **Aceita pasta trocada?** Sim, sem alcance novo. Nesse caso ele só grava `null` no nome fixo `abertura`, e o caminho normal já grava ali este e outros arquivos. O leitor da prova recusa a pasta que é link (`registros_do_doutor`, `bin/forge-check`).
- **Há `except` novo sem mutante?** O corpo da captura nova tem mutante; o tipo dela, não: A3.

afrouxamento real: não. O registro velho deixa de valer em mais casos, e nenhum leitor passou a aceitar mais. As specs antigas de mutantes foram adaptadas às duas chamadas da anulação. Retirada só a chamada de dentro de `gravar_abertura`, numa cópia de rascunho, quatro testes falham.

## Gatilhos
Gatilhos: controles do Forge (hook `doutor`, sensível da catraca).

## Achados
- A3 (recomendado) hooks/doutor.py:400 · não explorável: o código está certo, falta teste. Com a captura estreitada para `FileNotFoundError` numa cópia, os 25 testes das duas classes passam, e a sonda com outro erro de sistema deixa o registro velho. Somar um caso com outro `OSError` e o mutante do tipo.

## Sondas

## Detalhe dos achados
**A3.** Evidência: o teste de `run()` que falha só produz `FileNotFoundError`, e o mutante dessa guarda troca o corpo, não o tipo. Severidade: informativa; sem caminho de ataque, porque a captura atual cobre todo `OSError`. Risco: uma mudança futura estreitar o tipo sem teste vermelho. Esforço: P. Dono: o autor do PR 1708.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, os testes acima, dez sondas locais do SessionStart em projeto e HOME descartáveis (no head e no código anterior) e duas cópias de rascunho com a guarda alterada. O varredor de segredos, o de dependências e o SAST seguem como lacuna registrada na rodada anterior. O delta não traz credencial, dado pessoal nem dependência.
