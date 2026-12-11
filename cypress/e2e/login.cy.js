describe('Inicio de sesión', () => {
  beforeEach(() => cy.visit('/resenas/'));

  it('rechaza una contraseña incorrecta', () => {
    cy.env(['USUARIO']).then(({ USUARIO }) => {
      cy.get('#usuario').type(USUARIO);
    });
    cy.get('#clave').type('clave-incorrecta');
    cy.get('#ingresar').click();
    cy.get('#mensaje').should('be.visible').and('contain', 'No se pudo ingresar');
  });

  it('entra con las credenciales correctas', () => {
    cy.env(['USUARIO', 'CLAVE']).then(({ USUARIO, CLAVE }) => {
      cy.get('#usuario').type(USUARIO);
      cy.get('#clave').type(CLAVE, { log: false });
    });
    cy.get('#ingresar').click();
    cy.get('#panel').should('be.visible');
    cy.get('#salir').should('be.visible');
  });
});
