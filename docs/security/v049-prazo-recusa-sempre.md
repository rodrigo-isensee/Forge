---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-prazo-recusa-sempre
commit: fac63266fe52e2f9a4cec9c3da13ac1e60a0b54b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049, E1.4348 (PR 1922)

Aprovado, sem achado. Na sessão reconhecida como do Forge, o prazo vencido antes da ferramenta recusa toda linha, e nada que era recusado passa a ser liberado.

Gatilhos: controle do Forge em `hooks/` (`hooks/_comum.py`).

- ci: fac63266fe52e2f9a4cec9c3da13ac1e60a0b54b verde

## Achados

## Sondas

## O que foi conferido

| Requisito | Evidência | Resultado |
|---|---|---|
| Recusa sem depender do marcador | `hooks/_comum.py:2990` | a condição do marcador saiu; restam o hook com falha fechada e a raiz no clone |
| Sessão que não se decide a tempo | `hooks/_comum.py:3047` | recusa, como antes |
| Registro lento ou com erro | `hooks/_comum.py:3023` | não muda a decisão |
| Depois da ferramenta | `hooks/_comum.py:3040` | nunca recusa, como antes |
| Papel, ferramenta e pasta corrente | teste novo com nove casos | todos recusam e deixam a linha no registro |
| Leitura comum | teste com 22 linhas, sem forçar o prazo | todas passam, com a máquina carregada |
| Mensagem | `hooks/_comum.py:3060` | diz que o hook não decidiu, o motivo provável e o que fazer: dividir a chamada |
| Documentação | `docs/hooks.md` e a seção 7 da ADR 0009 | descrevem o que o código faz |
| Texto público | commit, corpo do PR, changelog, testes e documentos | descrevem a regra nova; não trazem receita de contorno |

A identificação da sessão, a regra do erro interno e os outros hooks não mudaram neste diff e ficam fora deste veredito.

## Há afrouxamento real de controle?
**afrouxamento real: não.** A condição nova é a antiga com um requisito a menos para recusar: todo caso que recusava continua recusando, e o resto da decisão não mudou. Os dois testes que tiveram o valor esperado trocado passaram de liberar para recusar; nenhum foi no sentido contrário. O mutante alterado em `tests/mutantes/v0481-prazo-forge.json` só acompanha a linha nova e guarda o mesmo ponto.

## Provas
- `tests.test_hooks.PrazoVencidoNaSessaoDoForge`: 11 testes, `OK`, na cópia de revisão.
- Sonda própria com o prazo forçado e uma leitura simples, na sessão do Forge: raiz direta, raiz por ligação simbólica e pasta corrente numa subpasta recusam com código 2.
- Sonda própria com o `git` parado, no prazo comum e no alongado por carga simulada: três linhas em cada um, todas recusadas antes do corte de 10 s (3,8 s e 8,3 s no pior caso).
- Mutação das duas specs do diff: verde no CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `unittest`, sondas locais e os checks do PR. A suíte inteira é a do CI. O diff não traz dependência nem segredo.
