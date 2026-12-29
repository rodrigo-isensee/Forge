---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-prazo-recusa-sempre
commit: fac63266fe52e2f9a4cec9c3da13ac1e60a0b54b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049-prazo-recusa-sempre (PR 1922, E1.4347)

afrouxamento real: não. O diff só tira uma condição que estreitava a recusa; nenhuma recusa de antes deixa de existir.

## Parecer
Aprovado, sem achado.

- **Escopo:** uma condição a menos em `recusa_no_prazo` (`hooks/_comum.py`), um comportamento só. O resto do diff é documento, teste, fixture, mutante e fragmento.
- **Só aperta:** a condição removida era um dos termos de um "e" que leva a recusar; sem ela, o ramo só pode recusar mais. Comparei a função da base com a do head em 144 combinações de raiz da sessão, pasta corrente, marcador e tipo de hook, com repositórios reais no disco: nenhuma recusa perdida, e toda diferença é uma recusa nova na sessão do Forge.
- **Sessão de projeto e sessão fora do Forge:** decidem igual nas 144 combinações.
- **Depois da ferramenta:** segue sem recusar; quem decide isso é `prazo_vencido`, que o diff não toca.
- **Documentos:** a linha da seção 7 da ADR 0009 e as duas de `docs/hooks.md` acrescentam só a sessão do Forge e, na ADR, que depois da ferramenta não há recusa. As duas coisas são o que o código faz, e nenhuma outra regra muda nessas linhas.
- **Mutante realinhado:** em `tests/mutantes/v0481-prazo-forge.json` mudam o texto da guarda e a linha procurada, que acompanha o código. A troca aplicada e o teste que a pega são os mesmos; prova o mesmo de antes.
- **Mutantes novos:** em `tests/mutantes/v049-prazo-recusa-sempre.json`, um repõe a condição e o outro recusa depois da ferramenta; cada um aponta um teste de comportamento. A mutação das duas specs está verde no CI.
- **Testes:** dois valores esperados mudam, os dois da regra antiga, e o corpo do PR os declara. O nome `test_sessao_do_forge_recusa_so_a_linha_marcada` já não descreve o caso; o PR diz por que ele fica.

Rodado aqui: os seis testes de `PrazoVencidoNaSessaoDoForge` que o diff mudou ou criou e `Hooks.test_fixtures_do_vigia_prazo_trava`, que roda a fixture nova (7, OK).

- ci: fac63266fe52e2f9a4cec9c3da13ac1e60a0b54b verde
