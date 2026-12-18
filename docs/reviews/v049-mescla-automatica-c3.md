---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c3
commit: 8f759d1d8c85a6f77a6776693370bbeb564b4ad7
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2772, PR 1586, 3º corte da mescla automática, RB5), revalidação da volta 4

Revalidação no head `8f759d1d`, 4ª rodada, junto com o QA e a segurança. Li só o delta do `forge-check parecer delta docs/reviews/v049-mescla-automatica-c3.md`, intervalo `3bece30f..8f759d1d`. No domínio entram `bin/forge-fechar` e `tests/test_fechar_automatico.py`. Nenhuma spec de `tests/mutantes/` mudou.

afrouxamento real: não. A volta só soma paradas: o parecer com `contrato: 0` deixa de vencer o vigente, e pareceres divergentes da mesma branch param o `--disparo`. O caminho manual não mudou.

## Achados
- A1 (bloqueante) bin/forge-fechar:2647 · guarda nova sem mutante declarado: a escolha pelo validar_documento (contrato 0 e sem frontmatter não contam) não tem linha em tests/mutantes/v049-mescla-automatica-c3*.json (R-REVIEW, guardas do diff da classe C)
- A2 (bloqueante) bin/forge-fechar:2666 · guarda nova sem mutante declarado: o `if` do pareceres_divergentes não tem linha nas specs do pedido; o forge-mutante --cobertura --base 3bece30f a lista como sem mutante
- A3 (bloqueante) bin/forge-fechar:2686 · guarda nova sem mutante declarado: o `|| die` da divergência não tem linha nas specs; trocar o die por echo deixa a spec do pedido verde

## Parecer
Reprovado só pela declaração dos mutantes. O código está correto, e os testes matam as três trocas.

**Código.** O `parecer_aprovado_puro` agora escolhe o candidato pelo `validar_documento` do `forge-check`, a mesma escolha do `forge-check pr` (`bin/forge-check`, perto da linha 2677). Os erros crus para a regra da chave repetida continuam vindo do `ler_frontmatter`, porque as mensagens do `validar_documento` chegam com prefixo. Depois da escolha, o script chama o `pareceres_divergentes(achados, campos)` com a mesma forma de tupla (campos no índice 2) e o mesmo grupo por branch que o `pr` usa. Exceção no Python continua parando no `|| die` do 3c. A divergência só é avaliada depois da guarda do `erro`, e isso continua fechando a falha, porque o `erro` para antes.

**Testes.** São dois casos novos. A sonda S4 da segurança (o `contrato: 0` mais novo contra um vigente com aceite do dono) para em "aceite do dono". O caso dos divergentes (um reprovado mais antigo ao lado do aprovado) para em "divergentes". Os dois falhariam sem a mudança: o candidato mais novo, ou o aprovado, seria o escolhido e o merge seguiria.

**Guardas sem mutante (a pergunta do brief: reprova).** O delta traz três linhas de guarda novas e não muda nenhuma spec. O `bin/forge-mutante --cobertura --base 3bece30f` lista as três como "texto sem mutante": 2647, 2666 e 2685/2686. Duas regras pedem um mutante por linha de guarda mudada num pedido de controle: as guardas do diff da classe C (`R-REVIEW`) e a seção "Mutantes declarados" de `skills/qa-testing/SKILL.md`, que trata a falta como bloqueante. Rodei as trocas à mão numa spec fora do repositório (`bin/forge-mutante`), e as três morreram:
- `validar_documento` trocado por `ler_frontmatter` na linha 2647: morre pelo teste do `contrato: 0`;
- `if False and (...)` no `pareceres_divergentes` da linha 2666: morre pelo teste dos divergentes;
- `die` trocado por `echo` na linha 2686: morre pelo teste dos divergentes.

Correção: o autor declara essas três trocas, com os testes acima, em `tests/mutantes/v049-mescla-automatica-c3-2.json`. A spec tem 9 mutantes e passa a ter 12, abaixo do teto de 16. Não há mudança de código nem de teste.

Ferramentas (citadas, sem refazer): o run de CI do head `8f759d1d` (50283960686) terminou com 21 jobs verdes e 5 pulados, incluindo a mutação das duas specs, a suíte de 1 a 10, a instalação e o shellcheck da bateria. À mão, rodei o módulo `tests.test_fechar_automatico` em ambiente limpo: 63 OK em 151 s.

- ci: 8f759d1d8c85a6f77a6776693370bbeb564b4ad7 verde
Run 50283960686 do head: success. O head atual do PR, `8d313cc2`, só traz o parecer de segurança depois dele.
